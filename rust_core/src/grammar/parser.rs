//! Parser primitives with #[inline] optimizations
//!
//! This module provides high-performance parser primitives with inline optimizations.

use crate::grammar::tokenizer::{Token, TokenKind};
use crate::grammar::errors::{GrammarError, Span};
use crate::grammar::ast::{AstNode, AstKind};
use std::cmp::{min, max};

/// Parse result type
pub type ParseResult<T> = Result<T, GrammarError>;

/// Parser with inline optimizations
pub struct Parser<'a> {
    tokens: &'a [Token],
    position: usize,
}

impl<'a> Parser<'a> {
    /// Create new parser
    #[inline]
    pub fn new(tokens: &'a [Token]) -> Self {
        Self {
            tokens,
            position: 0,
        }
    }
    
    /// Parse program (statements)
    pub fn parse(&mut self) -> ParseResult<AstNode> {
        self.program()
    }
    
    /// Parse program (sequence of statements)
    fn program(&mut self) -> ParseResult<AstNode> {
        let start_span = if !self.is_at_end() {
            self.peek().span
        } else {
            Span::new(1, 1, 1, 1)
        };
        
        let mut statements = Vec::new();
        
        while !self.is_at_end() && self.peek().kind != TokenKind::Eof {
            match self.statement() {
                Ok(stmt) => statements.push(stmt),
                Err(e) => return Err(e),
            }
        }
        
        let end_span = if !statements.is_empty() {
            statements.last().unwrap().span
        } else {
            start_span
        };
        
        let span = Span::new(
            start_span.start_line,
            start_span.start_column,
            end_span.end_line,
            end_span.end_column,
        );
        
        Ok(AstNode::new(AstKind::Program, span, statements))
    }
    
    /// Parse statement
    fn statement(&mut self) -> ParseResult<AstNode> {
        // Skip empty statements (semicolons)
        while self.match_token(TokenKind::Semicolon) {
            // Skip multiple semicolons
        }
        
        // Check if we're at end after skipping semicolons
        if self.is_at_end() || self.peek().kind == TokenKind::Eof {
            // Return empty statement
            let span = self.previous().span;
            return Ok(AstNode::new(AstKind::Null, span, vec![]));
        }
        
        // Variable declaration: нека x = ... or променлива x = ...
        if self.match_token(TokenKind::Let) || self.match_keyword("променлива") {
            return self.let_statement();
        }
        
        // Print statement: печат(...) or Печат(...) (case-insensitive check)
        if self.match_token(TokenKind::Print) || (self.check(TokenKind::Identifier) && (self.peek().value.to_lowercase() == "печат")) {
            if !self.match_token(TokenKind::Print) {
                self.advance(); // Skip identifier "Печат"
            }
            return self.print_statement();
        }
        
        // If statement: ако ... тогава ... иначе ... край
        if self.match_token(TokenKind::If) {
            return self.if_statement();
        }
        
        // While statement: докато ... край
        if self.match_token(TokenKind::While) {
            return self.while_statement();
        }
        
        // Return statement: връщай ... or дай ...
        if self.match_token(TokenKind::Return) || self.match_keyword("дай") {
            return self.return_statement();
        }
        
        // Block: начало ... край
        if self.check_keyword("начало") {
            return self.block_statement();
        }
        
        // Expression statement (assignment or function call)
        // Check for augmented assignment first
        if self.check(TokenKind::Identifier) {
            let ident_span = self.peek().span;
            let ident_value = self.peek().value.clone();
            if (self.peek_at(1).kind == TokenKind::Plus || self.peek_at(1).kind == TokenKind::Minus) 
                && self.peek_at(2).kind == TokenKind::Equals {
                // Augmented assignment statement: x += y or x -= y
                self.advance(); // consume identifier
                let op_kind = self.peek().kind;
                self.advance(); // consume + or -
                self.advance(); // consume =
                let value = self.expression()?;
                let span = Span::new(
                    ident_span.start_line,
                    ident_span.start_column,
                    value.span.end_line,
                    value.span.end_column,
                );
                let ident_node = AstNode::with_value(AstKind::Identifier, ident_span, ident_value, vec![]);
                let binary_op = if op_kind == TokenKind::Plus {
                    AstKind::Binary
                } else {
                    AstKind::Binary
                };
                let add_expr = AstNode::new(binary_op, span, vec![ident_node.clone(), value]);
                let result = AstNode::new(AstKind::Assign, span, vec![ident_node, add_expr]);
                self.match_token(TokenKind::Semicolon);
                return Ok(result);
            }
        }
        
        let result = self.expression_statement()?;
        
        // Optional semicolon at end
        self.match_token(TokenKind::Semicolon);
        
        Ok(result)
    }
    
    /// Parse let statement: нека x = ...
    fn let_statement(&mut self) -> ParseResult<AstNode> {
        let start_span = self.previous().span;
        
        // Parse identifier
        let name_token = self.consume(TokenKind::Identifier, "Expected identifier after 'нека'")?;
        let name = name_token.value.clone();
        
        // Parse = 
        self.consume(TokenKind::Equals, "Expected '=' after identifier")?;
        
        // Parse expression
        let value = self.expression()?;
        
        let span = Span::new(
            start_span.start_line,
            start_span.start_column,
            value.span.end_line,
            value.span.end_column,
        );
        
        Ok(AstNode::with_value(AstKind::Var, span, name, vec![value]))
    }
    
    /// Parse print statement: печат(...) or Печат(...)
    fn print_statement(&mut self) -> ParseResult<AstNode> {
        let start_span = self.previous().span;
        
        self.consume(TokenKind::LeftParen, "Expected '(' after 'печат'")?;
        
        // Parse multiple arguments separated by commas
        let mut args = Vec::new();
        if !self.check(TokenKind::RightParen) {
            loop {
                args.push(self.expression()?);
                if !self.match_token(TokenKind::Comma) {
                    break;
                }
            }
        }
        
        self.consume(TokenKind::RightParen, "Expected ')' after arguments")?;
        
        let end_span = self.previous().span;
        let span = Span::new(
            start_span.start_line,
            start_span.start_column,
            end_span.end_line,
            end_span.end_column,
        );
        
        let mut call_args = vec![AstNode::with_value(AstKind::Identifier, start_span, "печат".to_string(), vec![])];
        call_args.extend(args);
        
        Ok(AstNode::new(AstKind::Call, span, call_args))
    }
    
    /// Parse if statement: ако ... тогава ... иначе ... край
    fn if_statement(&mut self) -> ParseResult<AstNode> {
        let start_span = self.previous().span;
        
        // Parse condition
        let condition = self.expression()?;
        
        // Parse тогава (optional)
        if self.match_keyword("тогава") {
            // Skip тогава
        }
        
        // Parse then branch
        let then_branch = self.statement()?;
        
        // Parse else/else_if
        let mut else_branch = None;
        if self.match_token(TokenKind::Else) {
            else_branch = Some(self.statement()?);
        } else if self.match_keyword("иначе_ако") {
            // Parse else_if as nested if
            let else_if_condition = self.expression()?;
            if self.match_keyword("тогава") {
                // Skip тогава
            }
            let else_if_then = self.statement()?;
            let mut else_if_else = None;
            if self.match_token(TokenKind::Else) {
                else_if_else = Some(self.statement()?);
            }
            // Create nested if for else_if
            let nested_if_span = Span::new(
                else_if_condition.span.start_line,
                else_if_condition.span.start_column,
                else_if_then.span.end_line,
                else_if_then.span.end_column,
            );
            let nested_if = AstNode::new(AstKind::If, nested_if_span, vec![
                else_if_condition,
                else_if_then,
                else_if_else.unwrap_or_else(|| AstNode::new(AstKind::Null, nested_if_span, vec![])),
            ]);
            else_branch = Some(nested_if);
        }
        
        // Parse край (optional)
        if self.match_keyword("край") {
            // Skip край
        }
        
        let end_span = if let Some(ref else_b) = else_branch {
            else_b.span
        } else {
            then_branch.span
        };
        
        let span = Span::new(
            start_span.start_line,
            start_span.start_column,
            end_span.end_line,
            end_span.end_column,
        );
        
        let mut children = vec![condition, then_branch];
        if let Some(else_b) = else_branch {
            children.push(else_b);
        } else {
            children.push(AstNode::new(AstKind::Null, span, vec![]));
        }
        
        Ok(AstNode::new(AstKind::If, span, children))
    }
    
    /// Parse while statement: докато ... край
    fn while_statement(&mut self) -> ParseResult<AstNode> {
        let start_span = self.previous().span;
        
        let condition = self.expression()?;
        let body = self.statement()?;
        
        if self.match_keyword("край") {
            // Skip край
        }
        
        let span = Span::new(
            start_span.start_line,
            start_span.start_column,
            body.span.end_line,
            body.span.end_column,
        );
        
        Ok(AstNode::new(AstKind::While, span, vec![condition, body]))
    }
    
    /// Parse for statement: за елемент в списък
    fn for_statement(&mut self) -> ParseResult<AstNode> {
        let start_span = self.previous().span;
        
        // Parse variable name
        let var_token = self.consume(TokenKind::Identifier, "Expected identifier after 'за'")?;
        let var_name = var_token.value.clone();
        let var_span = var_token.span;
        
        // Parse "в"
        self.consume(TokenKind::In, "Expected 'в' after variable name")?;
        
        // Parse iterable expression
        let iterable = self.expression()?;
        
        // Parse body
        let body = self.statement()?;
        
        if self.match_keyword("край") {
            // Skip край
        }
        
        let span = Span::new(
            start_span.start_line,
            start_span.start_column,
            body.span.end_line,
            body.span.end_column,
        );
        
        let var_node = AstNode::with_value(AstKind::Identifier, var_span, var_name, vec![]);
        
        Ok(AstNode::new(AstKind::For, span, vec![var_node, iterable, body]))
    }
    
    /// Parse return statement: връщай ...
    fn return_statement(&mut self) -> ParseResult<AstNode> {
        let start_span = self.previous().span;
        
        let value = if !self.check(TokenKind::Semicolon) && !self.is_at_end() {
            Some(self.expression()?)
        } else {
            None
        };
        
        let end_span = if let Some(ref v) = value {
            v.span
        } else {
            start_span
        };
        
        let span = Span::new(
            start_span.start_line,
            start_span.start_column,
            end_span.end_line,
            end_span.end_column,
        );
        
        let mut children = vec![];
        if let Some(v) = value {
            children.push(v);
        }
        
        Ok(AstNode::new(AstKind::Return, span, children))
    }
    
    /// Parse block statement: начало ... край
    fn block_statement(&mut self) -> ParseResult<AstNode> {
        // Consume "начало"
        let start_span = self.peek().span;
        self.advance(); // Skip keyword
        
        let mut statements = Vec::new();
        
        while !self.is_at_end() && !self.check_keyword("край") {
            match self.statement() {
                Ok(stmt) => statements.push(stmt),
                Err(e) => return Err(e),
            }
        }
        
        // Consume "край"
        let end_span = if self.match_keyword("край") {
            self.previous().span
        } else {
            self.peek().span
        };
        
        let span = Span::new(
            start_span.start_line,
            start_span.start_column,
            end_span.end_line,
            end_span.end_column,
        );
        
        Ok(AstNode::new(AstKind::Block, span, statements))
    }
    
    /// Parse expression statement
    fn expression_statement(&mut self) -> ParseResult<AstNode> {
        self.expression()
    }
    
    /// Check if current token is a keyword with given value
    fn check_keyword(&self, keyword: &str) -> bool {
        if self.is_at_end() {
            return false;
        }
        let token = self.peek();
        // Check if it's a keyword token or identifier with matching value
        (token.kind == TokenKind::Identifier || token.kind == TokenKind::If || token.kind == TokenKind::Else || token.kind == TokenKind::Let || token.kind == TokenKind::Print || token.kind == TokenKind::While || token.kind == TokenKind::Return || token.kind == TokenKind::End)
            && token.value == keyword
    }
    
    /// Match keyword
    fn match_keyword(&mut self, keyword: &str) -> bool {
        if self.check_keyword(keyword) {
            self.advance();
            true
        } else {
            false
        }
    }
    
    /// Parse expression (recursive descent)
    #[inline]
    fn expression(&mut self) -> ParseResult<AstNode> {
        self.assignment()
    }
    
    /// Parse assignment
    #[inline]
    fn assignment(&mut self) -> ParseResult<AstNode> {
        let expr = self.equality()?;
        
        // Check for augmented assignments: +=, -=, *=, /=
        if self.check(TokenKind::Plus) && self.peek_at(1).kind == TokenKind::Equals {
            self.advance(); // consume +
            self.advance(); // consume =
            let value = self.assignment()?;
            let span = Span::new(
                expr.span.start_line,
                expr.span.start_column,
                value.span.end_line,
                value.span.end_column,
            );
            // x += y is equivalent to x = x + y
            let add_expr = AstNode::new(AstKind::Binary, span, vec![expr.clone(), value]);
            return Ok(AstNode::new(AstKind::Assign, span, vec![expr, add_expr]));
        }
        
        if self.check(TokenKind::Minus) && self.peek_at(1).kind == TokenKind::Equals {
            self.advance(); // consume -
            self.advance(); // consume =
            let value = self.assignment()?;
            let span = Span::new(
                expr.span.start_line,
                expr.span.start_column,
                value.span.end_line,
                value.span.end_column,
            );
            // x -= y is equivalent to x = x - y
            let sub_expr = AstNode::new(AstKind::Binary, span, vec![expr.clone(), value]);
            return Ok(AstNode::new(AstKind::Assign, span, vec![expr, sub_expr]));
        }
        
        if self.match_token(TokenKind::Equals) {
            let value = self.assignment()?;
            return Ok(AstNode::new(
                AstKind::Assign,
                expr.span,
                vec![expr, value],
            ));
        }
        
        Ok(expr)
    }
    
    /// Parse equality
    #[inline]
    fn equality(&mut self) -> ParseResult<AstNode> {
        let mut expr = self.comparison()?;
        
        while self.match_token(TokenKind::Equals) || self.match_token(TokenKind::NotEquals) {
            let _operator = self.previous().kind;
            let right = self.comparison()?;
            let span = Span::new(
                min(expr.span.start_line, right.span.start_line),
                min(expr.span.start_column, right.span.start_column),
                max(expr.span.end_line, right.span.end_line),
                max(expr.span.end_column, right.span.end_column),
            );
            expr = AstNode::new(
                AstKind::Binary,
                span,
                vec![expr, right],
            );
        }
        
        Ok(expr)
    }
    
    /// Parse comparison
    #[inline]
    fn comparison(&mut self) -> ParseResult<AstNode> {
        let mut expr = self.term()?;
        
        while self.match_token(TokenKind::GreaterThan)
            || self.match_token(TokenKind::GreaterThanOrEqual)
            || self.match_token(TokenKind::LessThan)
            || self.match_token(TokenKind::LessThanOrEqual)
        {
            let _operator = self.previous().kind;
            let right = self.term()?;
            let span = Span::new(
                min(expr.span.start_line, right.span.start_line),
                min(expr.span.start_column, right.span.start_column),
                max(expr.span.end_line, right.span.end_line),
                max(expr.span.end_column, right.span.end_column),
            );
            expr = AstNode::new(
                AstKind::Binary,
                span,
                vec![expr, right],
            );
        }
        
        Ok(expr)
    }
    
    /// Parse term
    #[inline]
    fn term(&mut self) -> ParseResult<AstNode> {
        let mut expr = self.factor()?;
        
        while self.match_token(TokenKind::Plus) || self.match_token(TokenKind::Minus) {
            let _operator = self.previous().kind;
            let right = self.factor()?;
            let span = Span::new(
                min(expr.span.start_line, right.span.start_line),
                min(expr.span.start_column, right.span.start_column),
                max(expr.span.end_line, right.span.end_line),
                max(expr.span.end_column, right.span.end_column),
            );
            expr = AstNode::new(
                AstKind::Binary,
                span,
                vec![expr, right],
            );
        }
        
        Ok(expr)
    }
    
    /// Parse factor
    #[inline]
    fn factor(&mut self) -> ParseResult<AstNode> {
        let mut expr = self.unary()?;
        
        while self.match_token(TokenKind::Multiply) || self.match_token(TokenKind::Divide) || self.match_token(TokenKind::Modulo) {
            let _operator = self.previous().kind;
            let right = self.unary()?;
            let span = Span::new(
                min(expr.span.start_line, right.span.start_line),
                min(expr.span.start_column, right.span.start_column),
                max(expr.span.end_line, right.span.end_line),
                max(expr.span.end_column, right.span.end_column),
            );
            expr = AstNode::new(
                AstKind::Binary,
                span,
                vec![expr, right],
            );
        }
        
        Ok(expr)
    }
    
    /// Parse unary
    #[inline]
    fn unary(&mut self) -> ParseResult<AstNode> {
        if self.match_token(TokenKind::Not) || self.match_token(TokenKind::Minus) {
            let _operator = self.previous().kind;
            let right = self.unary()?;
            return Ok(AstNode::new(
                AstKind::Unary,
                right.span,
                vec![right],
            ));
        }
        
        self.primary()
    }
    
    /// Parse primary
    #[inline]
    fn primary(&mut self) -> ParseResult<AstNode> {
        if self.match_token(TokenKind::Number) {
            let token = self.previous();
            return Ok(AstNode::new(
                AstKind::Number,
                token.span,
                vec![],
            ));
        }
        
        if self.match_token(TokenKind::String) {
            let token = self.previous();
            return Ok(AstNode::new(
                AstKind::String,
                token.span,
                vec![],
            ));
        }
        
        if self.match_token(TokenKind::Boolean) {
            let token = self.previous();
            return Ok(AstNode::new(
                AstKind::Boolean,
                token.span,
                vec![],
            ));
        }
        
        if self.match_token(TokenKind::Null) {
            let token = self.previous();
            return Ok(AstNode::new(
                AstKind::Null,
                token.span,
                vec![],
            ));
        }
        
        // List literal: [expr1, expr2, ...] - check before identifier
        // This must be checked before identifier to avoid confusion with index access
        if self.check(TokenKind::LeftBracket) {
            // Check if previous token was identifier (then it's index access, not list literal)
            let is_list_literal = if self.position > 0 {
                let prev = &self.tokens[self.position - 1];
                prev.kind != TokenKind::Identifier && prev.kind != TokenKind::RightBracket && prev.kind != TokenKind::RightParen
            } else {
                true
            };
            
            if is_list_literal {
                self.advance(); // consume [
                let start_span = self.previous().span;
                let mut elements = Vec::new();
                
                if !self.check(TokenKind::RightBracket) {
                    loop {
                        elements.push(self.expression()?);
                        if !self.match_token(TokenKind::Comma) {
                            break;
                        }
                    }
                }
                
                self.consume(TokenKind::RightBracket, "Expected ']' after list elements")?;
                let span = Span::new(
                    start_span.start_line,
                    start_span.start_column,
                    self.previous().span.end_line,
                    self.previous().span.end_column,
                );
                return Ok(AstNode::new(AstKind::Call, span, elements));
            }
        }
        
        if self.match_token(TokenKind::Identifier) {
            let token = self.previous();
            let mut expr = AstNode::new(
                AstKind::Identifier,
                token.span,
                vec![],
            );
            
            // Parse postfix operators: call, index, attribute access
            loop {
                // Function call: идентификатор(...)
                if self.match_token(TokenKind::LeftParen) {
                    let mut args = Vec::new();
                    if !self.check(TokenKind::RightParen) {
                        loop {
                            args.push(self.expression()?);
                            if !self.match_token(TokenKind::Comma) {
                                break;
                            }
                        }
                    }
                    self.consume(TokenKind::RightParen, "Expected ')' after arguments")?;
                    let span = Span::new(
                        expr.span.start_line,
                        expr.span.start_column,
                        self.previous().span.end_line,
                        self.previous().span.end_column,
                    );
                    expr = AstNode::new(AstKind::Call, span, vec![expr].into_iter().chain(args).collect());
                    continue;
                }
                
                // Index access: идентификатор[...] or slice: идентификатор[start:end:step]
                if self.match_token(TokenKind::LeftBracket) {
                    // Check for slice syntax [start:end:step] or [start:end] or [:end] or [start:]
                    if self.check(TokenKind::Colon) || (!self.check(TokenKind::RightBracket) && !self.is_at_end()) {
                        // Try to parse as slice
                        let start = if !self.check(TokenKind::Colon) && !self.check(TokenKind::RightBracket) {
                            Some(self.expression()?)
                        } else {
                            None
                        };
                        
                        if self.match_token(TokenKind::Colon) {
                            // Slice syntax
                            let end = if !self.check(TokenKind::Colon) && !self.check(TokenKind::RightBracket) {
                                Some(self.expression()?)
                            } else {
                                None
                            };
                            
                            let step = if self.match_token(TokenKind::Colon) {
                                if !self.check(TokenKind::RightBracket) {
                                    Some(self.expression()?)
                                } else {
                                    None
                                }
                            } else {
                                None
                            };
                            
                            self.consume(TokenKind::RightBracket, "Expected ']' after slice")?;
                            
                            // Build slice AST (using Index with special structure)
                            let expr_span = expr.span;
                            let mut slice_children = vec![expr];
                            if let Some(s) = start {
                                slice_children.push(s);
                            } else {
                                slice_children.push(AstNode::new(AstKind::Null, self.previous().span, vec![]));
                            }
                            if let Some(e) = end {
                                slice_children.push(e);
                            } else {
                                slice_children.push(AstNode::new(AstKind::Null, self.previous().span, vec![]));
                            }
                            if let Some(st) = step {
                                slice_children.push(st);
                            }
                            
                            let span = Span::new(
                                expr_span.start_line,
                                expr_span.start_column,
                                self.previous().span.end_line,
                                self.previous().span.end_column,
                            );
                            expr = AstNode::new(AstKind::Index, span, slice_children);
                            continue;
                        } else {
                            // Regular index
                            let index = start.expect("Expected index expression");
                            self.consume(TokenKind::RightBracket, "Expected ']' after index")?;
                            let span = Span::new(
                                expr.span.start_line,
                                expr.span.start_column,
                                index.span.end_line,
                                index.span.end_column,
                            );
                            expr = AstNode::new(AstKind::Index, span, vec![expr, index]);
                            continue;
                        }
                    } else {
                        // Empty index [] - parse as empty
                        self.consume(TokenKind::RightBracket, "Expected ']' after index")?;
                        let span = Span::new(
                            expr.span.start_line,
                            expr.span.start_column,
                            self.previous().span.end_line,
                            self.previous().span.end_column,
                        );
                        expr = AstNode::new(AstKind::Index, span, vec![expr, AstNode::new(AstKind::Null, span, vec![])]);
                        continue;
                    }
                }
                
                // Attribute access: идентификатор.атрибут
                if self.match_token(TokenKind::Dot) {
                    let attr_token = self.consume(TokenKind::Identifier, "Expected identifier after '.'")?;
                    let attr = AstNode::with_value(
                        AstKind::Identifier,
                        attr_token.span,
                        attr_token.value.clone(),
                        vec![],
                    );
                    let span = Span::new(
                        expr.span.start_line,
                        expr.span.start_column,
                        attr.span.end_line,
                        attr.span.end_column,
                    );
                    expr = AstNode::new(AstKind::Index, span, vec![expr, attr]);
                    continue;
                }
                
                break;
            }
            
            return Ok(expr);
        }
        
        if self.match_token(TokenKind::LeftParen) {
            let expr = self.expression()?;
            self.consume(TokenKind::RightParen, "Expected ')' after expression")?;
            return Ok(expr);
        }
        
        
        // Dictionary literal: {key1: value1, key2: value2, ...}
        if self.match_token(TokenKind::LeftBrace) {
            let start_span = self.previous().span;
            let mut pairs = Vec::new();
            
            if !self.check(TokenKind::RightBrace) {
                loop {
                    let key = self.expression()?;
                    self.consume(TokenKind::Colon, "Expected ':' after dictionary key")?;
                    let value = self.expression()?;
                    pairs.push(AstNode::new(AstKind::Binary, key.span, vec![key, value]));
                    if !self.match_token(TokenKind::Comma) {
                        break;
                    }
                }
            }
            
            self.consume(TokenKind::RightBrace, "Expected '}' after dictionary pairs")?;
            let span = Span::new(
                start_span.start_line,
                start_span.start_column,
                self.previous().span.end_line,
                self.previous().span.end_column,
            );
            return Ok(AstNode::new(AstKind::Call, span, pairs));
        }
        
        Err(GrammarError::expected_token(
            "expression",
            self.peek().span,
        ))
    }
    
    /// Match token
    #[inline]
    fn match_token(&mut self, kind: TokenKind) -> bool {
        if self.check(kind) {
            self.advance();
            true
        } else {
            false
        }
    }
    
    /// Check if current token matches
    #[inline]
    fn check(&self, kind: TokenKind) -> bool {
        !self.is_at_end() && self.peek().kind == kind
    }
    
    /// Advance to next token
    #[inline]
    fn advance(&mut self) -> &Token {
        if !self.is_at_end() {
            self.position += 1;
        }
        self.previous()
    }
    
    /// Check if at end
    #[inline]
    fn is_at_end(&self) -> bool {
        self.peek().kind == TokenKind::Eof
    }
    
    /// Peek current token
    #[inline]
    fn peek(&self) -> &Token {
        &self.tokens[self.position]
    }
    
    /// Peek token at offset
    #[inline]
    fn peek_at(&self, offset: usize) -> &Token {
        let idx = (self.position + offset).min(self.tokens.len() - 1);
        &self.tokens[idx]
    }
    
    /// Get previous token
    #[inline]
    fn previous(&self) -> &Token {
        &self.tokens[self.position - 1]
    }
    
    /// Consume token or error
    #[inline]
    fn consume(&mut self, kind: TokenKind, message: &str) -> ParseResult<&Token> {
        if self.check(kind) {
            Ok(self.advance())
        } else {
            Err(GrammarError::expected_token(message, self.peek().span))
        }
    }
}

