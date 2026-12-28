//! Numeric evaluation after the host has resolved cell types and coerced operands.

use crate::formula::{BinOp, UnOp};

/// Spreadsheet errors from numeric evaluation.
#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum NumericError {
    /// Division by zero, including zero raised to a negative exponent.
    DivisionByZero,
    /// Undefined real result or overflow.
    Number,
    /// The binary operator needs text, comparison or reference semantics.
    NonArithmetic,
}

fn number(value: f64) -> Result<f64, NumericError> {
    if !value.is_finite() {
        return Err(NumericError::Number);
    }
    Ok(if value == 0.0 { 0.0 } else { value })
}

impl BinOp {
    /// Evaluate an arithmetic operator. The caller handles type conversion and
    /// propagation of errors already present in either argument.
    pub fn arithmetic(self, left: f64, right: f64) -> Result<f64, NumericError> {
        number(match self {
            Self::Add => left + right,
            Self::Sub => left - right,
            Self::Mul => left * right,
            Self::Div if right == 0.0 => return Err(NumericError::DivisionByZero),
            Self::Div => left / right,
            Self::Pow if left == 0.0 && right == 0.0 => return Err(NumericError::Number),
            Self::Pow if left == 0.0 && right < 0.0 => return Err(NumericError::DivisionByZero),
            Self::Pow => left.powf(right),
            _ => return Err(NumericError::NonArithmetic),
        })
    }
}

impl UnOp {
    /// Evaluate a numeric prefix or postfix operator on a coerced operand.
    pub fn arithmetic(self, operand: f64) -> Result<f64, NumericError> {
        number(match self {
            Self::Plus => operand,
            Self::Neg => -operand,
            Self::Percent => operand / 100.0,
        })
    }
}

#[cfg(test)]
mod tests {
    use super::{BinOp, NumericError, UnOp};

    #[test]
    fn arithmetic_from_excel_tokens() {
        for (index, expected) in [5.0, -1.0, 6.0, 2.0 / 3.0, 8.0].into_iter().enumerate() {
            assert_eq!(BinOp::from_token(3 + index as u8).map(|op| op.arithmetic(2.0, 3.0)), Some(Ok(expected)));
        }
        assert_eq!(UnOp::Percent.arithmetic(25.0), Ok(0.25));
        assert_eq!(UnOp::Neg.arithmetic(0.0).map(f64::to_bits), Ok(0));
        assert_eq!(UnOp::Plus.arithmetic(-0.0).map(f64::to_bits), Ok(0));
        assert_eq!(BinOp::Range.arithmetic(1.0, 2.0), Err(NumericError::NonArithmetic));
    }

    #[test]
    fn errors_and_signed_zero() {
        for zero in [0.0, -0.0] {
            assert_eq!(BinOp::Div.arithmetic(1.0, zero), Err(NumericError::DivisionByZero));
            assert_eq!(BinOp::Pow.arithmetic(zero, -1.0), Err(NumericError::DivisionByZero));
            assert_eq!(BinOp::Pow.arithmetic(zero, zero), Err(NumericError::Number));
        }
        assert_eq!(BinOp::Pow.arithmetic(-3.0, 0.5), Err(NumericError::Number));
        assert_eq!(BinOp::Mul.arithmetic(f64::MAX, 2.0), Err(NumericError::Number));
        assert_eq!(BinOp::Div.arithmetic(-0.0, 3.0).map(f64::to_bits), Ok(0));
    }
}
