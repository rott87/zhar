//! Type System v3 for ЖАР.
//!
//! Provides:
//! - Type unification and inference
//! - Generics, union, and option types
//! - Semantic checking
//! - Type annotations and constraints

use std::collections::HashMap;
use std::fmt;

/// Type representation
#[derive(Debug, Clone, PartialEq, Eq, Hash)]
pub enum Type {
    /// Primitive types
    Int,
    Float,
    Bool,
    String,
    Null,
    
    /// Composite types
    List(Box<Type>),
    Dict(Box<Type>, Box<Type>), // key type, value type
    Tuple(Vec<Type>),
    Set(Box<Type>),
    
    /// Function types
    Function {
        params: Vec<Type>,
        return_type: Box<Type>,
    },
    
    /// Generic types
    Generic(String),
    
    /// Union types
    Union(Vec<Type>),
    
    /// Option types
    Option(Box<Type>),
    
    /// Type variable (for inference)
    Var(usize),
    
    /// Unknown type
    Unknown,
    
    /// Any type
    Any,
}

impl Type {
    /// Create a new type variable
    pub fn new_var(id: usize) -> Self {
        Type::Var(id)
    }
    
    /// Create a generic type
    pub fn generic(name: &str) -> Self {
        Type::Generic(name.to_string())
    }
    
    /// Create an option type
    pub fn option(inner: Type) -> Self {
        Type::Option(Box::new(inner))
    }
    
    /// Create a union type
    pub fn union(types: Vec<Type>) -> Self {
        Type::Union(types)
    }
    
    /// Create a function type
    pub fn function(params: Vec<Type>, return_type: Type) -> Self {
        Type::Function {
            params,
            return_type: Box::new(return_type),
        }
    }
    
    /// Check if type is a type variable
    pub fn is_var(&self) -> bool {
        matches!(self, Type::Var(_))
    }
    
    /// Check if type is generic
    pub fn is_generic(&self) -> bool {
        matches!(self, Type::Generic(_))
    }
    
    /// Check if type is unknown
    pub fn is_unknown(&self) -> bool {
        matches!(self, Type::Unknown)
    }
}

impl fmt::Display for Type {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Type::Int => write!(f, "число"),
            Type::Float => write!(f, "дробно"),
            Type::Bool => write!(f, "булево"),
            Type::String => write!(f, "низ"),
            Type::Null => write!(f, "нищо"),
            Type::List(inner) => write!(f, "списък[{}]", inner),
            Type::Dict(key, val) => write!(f, "речник[{}:{}]", key, val),
            Type::Tuple(types) => {
                write!(f, "(")?;
                for (i, t) in types.iter().enumerate() {
                    if i > 0 {
                        write!(f, ", ")?;
                    }
                    write!(f, "{}", t)?;
                }
                write!(f, ")")
            }
            Type::Set(inner) => write!(f, "множество[{}]", inner),
            Type::Function { params, return_type } => {
                write!(f, "функция(")?;
                for (i, p) in params.iter().enumerate() {
                    if i > 0 {
                        write!(f, ", ")?;
                    }
                    write!(f, "{}", p)?;
                }
                write!(f, ") -> {}", return_type)
            }
            Type::Generic(name) => write!(f, "{}", name),
            Type::Union(types) => {
                write!(f, "(")?;
                for (i, t) in types.iter().enumerate() {
                    if i > 0 {
                        write!(f, " | ")?;
                    }
                    write!(f, "{}", t)?;
                }
                write!(f, ")")
            }
            Type::Option(inner) => write!(f, "опция[{}]", inner),
            Type::Var(id) => write!(f, "?{}", id),
            Type::Unknown => write!(f, "?"),
            Type::Any => write!(f, "всеки"),
        }
    }
}

/// Type environment (context for type checking)
#[derive(Debug, Clone)]
pub struct TypeEnv {
    /// Variable type bindings
    vars: HashMap<String, Type>,
    
    /// Function type bindings
    functions: HashMap<String, Type>,
    
    /// Generic type constraints
    constraints: HashMap<String, Vec<Type>>,
    
    /// Type variable counter
    var_counter: usize,
}

impl TypeEnv {
    /// Create new type environment
    pub fn new() -> Self {
        Self {
            vars: HashMap::new(),
            functions: HashMap::new(),
            constraints: HashMap::new(),
            var_counter: 0,
        }
    }
    
    /// Create new type variable
    pub fn new_var(&mut self) -> Type {
        let id = self.var_counter;
        self.var_counter += 1;
        Type::Var(id)
    }
    
    /// Bind variable to type
    pub fn bind_var(&mut self, name: &str, ty: Type) {
        self.vars.insert(name.to_string(), ty);
    }
    
    /// Get variable type
    pub fn get_var(&self, name: &str) -> Option<&Type> {
        self.vars.get(name)
    }
    
    /// Bind function to type
    pub fn bind_function(&mut self, name: &str, ty: Type) {
        self.functions.insert(name.to_string(), ty);
    }
    
    /// Get function type
    pub fn get_function(&self, name: &str) -> Option<&Type> {
        self.functions.get(name)
    }
    
    /// Add generic constraint
    pub fn add_constraint(&mut self, generic: &str, constraint: Type) {
        self.constraints
            .entry(generic.to_string())
            .or_insert_with(Vec::new)
            .push(constraint);
    }
}

impl Default for TypeEnv {
    fn default() -> Self {
        Self::new()
    }
}

/// Type unifier (for type inference)
#[derive(Debug, Clone)]
pub struct TypeUnifier {
    /// Substitutions (type variable -> type)
    substitutions: HashMap<usize, Type>,
}

impl TypeUnifier {
    /// Create new unifier
    pub fn new() -> Self {
        Self {
            substitutions: HashMap::new(),
        }
    }
    
    /// Unify two types
    pub fn unify(&mut self, t1: &Type, t2: &Type) -> Result<(), String> {
        let t1 = self.apply(t1);
        let t2 = self.apply(t2);
        
        match (&t1, &t2) {
            // Same types
            (a, b) if a == b => Ok(()),
            
            // Type variable on left
            (Type::Var(id), t) => {
                if self.occurs(*id, t) {
                    Err(format!("Circular type constraint: ?{} = {}", id, t))
                } else {
                    self.substitutions.insert(*id, t.clone());
                    Ok(())
                }
            }
            
            // Type variable on right
            (t, Type::Var(id)) => {
                if self.occurs(*id, t) {
                    Err(format!("Circular type constraint: {} = ?{}", t, id))
                } else {
                    self.substitutions.insert(*id, t.clone());
                    Ok(())
                }
            }
            
            // Lists
            (Type::List(inner1), Type::List(inner2)) => {
                self.unify(inner1, inner2)
            }
            
            // Dicts
            (Type::Dict(k1, v1), Type::Dict(k2, v2)) => {
                self.unify(k1, k2)?;
                self.unify(v1, v2)
            }
            
            // Tuples
            (Type::Tuple(types1), Type::Tuple(types2)) => {
                if types1.len() != types2.len() {
                    return Err(format!(
                        "Tuple length mismatch: {} vs {}",
                        types1.len(),
                        types2.len()
                    ));
                }
                for (t1, t2) in types1.iter().zip(types2.iter()) {
                    self.unify(t1, t2)?;
                }
                Ok(())
            }
            
            // Functions
            (
                Type::Function {
                    params: params1,
                    return_type: ret1,
                },
                Type::Function {
                    params: params2,
                    return_type: ret2,
                },
            ) => {
                if params1.len() != params2.len() {
                    return Err(format!(
                        "Function parameter count mismatch: {} vs {}",
                        params1.len(),
                        params2.len()
                    ));
                }
                for (p1, p2) in params1.iter().zip(params2.iter()) {
                    self.unify(p1, p2)?;
                }
                self.unify(ret1, ret2)
            }
            
            // Union types
            (Type::Union(types1), Type::Union(types2)) => {
                // Check if all types in t1 are in t2
                for t1 in types1 {
                    if !types2.iter().any(|t2| self.unify(t1, t2).is_ok()) {
                        return Err(format!("Union type mismatch: {} not in {}", t1, t2));
                    }
                }
                Ok(())
            }
            
            // Option types
            (Type::Option(inner1), Type::Option(inner2)) => {
                self.unify(inner1, inner2)
            }
            
            // Unknown types
            (Type::Unknown, _) | (_, Type::Unknown) => Ok(()),
            
            // Any type
            (Type::Any, _) | (_, Type::Any) => Ok(()),
            
            // Mismatch
            (a, b) => Err(format!("Type mismatch: {} vs {}", a, b)),
        }
    }
    
    /// Apply substitutions to type
    pub fn apply(&self, ty: &Type) -> Type {
        match ty {
            Type::Var(id) => {
                if let Some(subst) = self.substitutions.get(id) {
                    self.apply(subst)
                } else {
                    ty.clone()
                }
            }
            Type::List(inner) => Type::List(Box::new(self.apply(inner))),
            Type::Dict(key, val) => Type::Dict(
                Box::new(self.apply(key)),
                Box::new(self.apply(val)),
            ),
            Type::Tuple(types) => Type::Tuple(types.iter().map(|t| self.apply(t)).collect()),
            Type::Set(inner) => Type::Set(Box::new(self.apply(inner))),
            Type::Function { params, return_type } => Type::Function {
                params: params.iter().map(|p| self.apply(p)).collect(),
                return_type: Box::new(self.apply(return_type)),
            },
            Type::Union(types) => Type::Union(types.iter().map(|t| self.apply(t)).collect()),
            Type::Option(inner) => Type::Option(Box::new(self.apply(inner))),
            _ => ty.clone(),
        }
    }
    
    /// Check if type variable occurs in type
    fn occurs(&self, id: usize, ty: &Type) -> bool {
        match ty {
            Type::Var(vid) => {
                if *vid == id {
                    return true;
                }
                if let Some(subst) = self.substitutions.get(vid) {
                    self.occurs(id, subst)
                } else {
                    false
                }
            }
            Type::List(inner) => self.occurs(id, inner),
            Type::Dict(key, val) => self.occurs(id, key) || self.occurs(id, val),
            Type::Tuple(types) => types.iter().any(|t| self.occurs(id, t)),
            Type::Set(inner) => self.occurs(id, inner),
            Type::Function { params, return_type } => {
                params.iter().any(|p| self.occurs(id, p)) || self.occurs(id, return_type)
            }
            Type::Union(types) => types.iter().any(|t| self.occurs(id, t)),
            Type::Option(inner) => self.occurs(id, inner),
            _ => false,
        }
    }
}

impl Default for TypeUnifier {
    fn default() -> Self {
        Self::new()
    }
}

/// Type checker v3
#[allow(dead_code)]
#[derive(Debug, Clone)]
pub struct TypeChecker {
    env: TypeEnv,
    #[allow(dead_code)]
    pub unifier: TypeUnifier,
    #[allow(dead_code)]
    pub strict_mode: bool,
}

impl TypeChecker {
    /// Create new type checker
    pub fn new(strict_mode: bool) -> Self {
        Self {
            env: TypeEnv::new(),
            unifier: TypeUnifier::new(),
            strict_mode,
        }
    }
    
    /// Check type of expression
    pub fn check_expr(&mut self, _expr: &crate::grammar::ast::AstNode) -> Result<Type, String> {
        // Placeholder: In real implementation, this would check AST nodes
        // For now, return Unknown
        Ok(Type::Unknown)
    }
    
    /// Infer type of expression
    pub fn infer_type(&mut self, _expr: &crate::grammar::ast::AstNode) -> Result<Type, String> {
        // Placeholder: In real implementation, this would infer types
        // For now, return Unknown
        Ok(Type::Unknown)
    }
    
    /// Get type environment
    pub fn env(&self) -> &TypeEnv {
        &self.env
    }
    
    /// Get type environment (mutable)
    pub fn env_mut(&mut self) -> &mut TypeEnv {
        &mut self.env
    }
}

