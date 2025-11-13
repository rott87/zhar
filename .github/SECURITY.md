# Security Policy

## 🔒 Supported Versions

We actively support and provide security updates for the following versions:

| Version | Supported          |
| ------- | ------------------ |
| 2.2.x   | :white_check_mark: |
| 2.1.x   | :white_check_mark: |
| 2.0.x   | :x:                |
| < 2.0   | :x:                |

## 🚨 Reporting a Vulnerability

### How to Report

**Please do NOT report security vulnerabilities through public GitHub issues.**

Instead, please report them via one of the following methods:

1. **Email (Preferred):**
   - Email: security@zhar.bg
   - Subject: `[SECURITY] Brief description of vulnerability`

2. **GitHub Security Advisory:**
   - Go to: https://github.com/zhar-dev/zhar/security/advisories/new
   - Click "Report a vulnerability"
   - Fill out the security advisory form

3. **Private Issue (if email is not available):**
   - Create a private security issue
   - Mark it as "Security" label

### What to Include

When reporting a vulnerability, please include:

- **Type of vulnerability** (e.g., XSS, SQL injection, memory corruption)
- **Affected component** (e.g., VM, parser, FFI bridge)
- **Steps to reproduce** (if possible)
- **Potential impact** (e.g., data exposure, denial of service)
- **Suggested fix** (if you have one)

### Response Timeline

- **Initial Response:** Within 48 hours
- **Status Update:** Within 7 days
- **Fix Timeline:** Depends on severity
  - **Critical:** As soon as possible (typically within 7 days)
  - **High:** Within 30 days
  - **Medium:** Within 90 days
  - **Low:** Next release cycle

### Disclosure Policy

- We will acknowledge receipt of your vulnerability report within 48 hours
- We will provide regular updates on the status of the vulnerability
- We will notify you when the vulnerability is fixed
- We will credit you in the security advisory (unless you prefer to remain anonymous)
- We will coordinate public disclosure with you

## 🛡️ Security Best Practices

### For Users

1. **Keep ЖАР updated** - Always use the latest stable version
2. **Review dependencies** - Regularly update Python and Rust dependencies
3. **Use sandboxing** - When running untrusted code, use sandboxing features
4. **Validate input** - Always validate user input before processing
5. **Follow principle of least privilege** - Run with minimal required permissions

### For Developers

1. **Security reviews** - All code changes should undergo security review
2. **Dependency scanning** - Regularly scan for vulnerable dependencies
3. **Secure coding practices** - Follow secure coding guidelines
4. **Input validation** - Always validate and sanitize input
5. **Error handling** - Don't expose sensitive information in error messages

## 🔍 Security Features

ЖАР includes several security features:

- **Sandboxing** - Isolated execution environment
- **Memory safety** - Rust core provides memory safety guarantees
- **Input validation** - Built-in validation for user input
- **Secure defaults** - Secure by default configuration
- **Dependency scanning** - Automated vulnerability scanning

## 📚 Security Resources

- [Security Documentation](docs/SECURITY.md) - Detailed security documentation
- [Security Audit Reports](docs/SECURITY_AUDIT.md) - Security audit reports
- [CVE Database](https://cve.mitre.org/) - Common Vulnerabilities and Exposures
- [Rust Security Advisories](https://rustsec.org/) - Rust security advisories

## 🙏 Acknowledgments

We thank all security researchers who responsibly disclose vulnerabilities. Your contributions help make ЖАР more secure for everyone.

---

**Last Updated:** 2025-01-27  
**Contact:** security@zhar.bg

