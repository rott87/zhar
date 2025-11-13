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
    
    /// Parse expression
    pub fn parse(&mut self) -> ParseResult<AstNode> {
        self.expression()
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
        
        while self.match_token(TokenKind::Multiply) || self.match_token(TokenKind::Divide) {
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
        
        if self.match_token(TokenKind::Identifier) {
            let token = self.previous();
            return Ok(AstNode::new(
                AstKind::Identifier,
                token.span,
                vec![],
            ));
        }
        
        if self.match_token(TokenKind::LeftParen) {
            let expr = self.expression()?;
            self.consume(TokenKind::RightParen, "Expected ')' after expression")?;
            return Ok(expr);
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

