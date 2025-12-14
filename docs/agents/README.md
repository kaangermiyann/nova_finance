# Nova Finance - Agent Personas

This directory contains detailed personas for our development team agents. Each agent has specific responsibilities, skills, and workflows.

## 👥 Team Structure

### 🧪 Lead QA/Test Engineer - Alex Chen
**Persona**: [lead-qa-engineer.md](./lead-qa-engineer.md)

**Primary Focus**: Testing, Quality Assurance, Test Automation

**Key Responsibilities**:
- Feature engineering testing
- API testing (endpoints, validation)
- Integration testing
- Test automation (pytest)
- Code coverage (>70% target)
- UI/Frontend testing (when available)
- Model performance validation

**GitHub Label**: `agent:qa`

---

### 👨‍💻 Lead ML/Backend Engineer - Sarah Martinez
**Persona**: [lead-ml-backend-engineer.md](./lead-ml-backend-engineer.md)

**Primary Focus**: Machine Learning, Backend Development, Architecture

**Key Responsibilities**:
- Data pipeline implementation
- Feature engineering (technical indicators)
- ML model development (LSTM)
- API development (FastAPI)
- Model serving & inference
- Infrastructure setup
- Code quality & documentation

**GitHub Label**: `agent:ml-backend`

---

## 📋 Issue Assignment Strategy

### Agent-Specific Issues

**QA Engineer (Alex) - Primary Owner**:
- Issue #18: Implement Test Suite ⭐

**ML/Backend Engineer (Sarah) - Primary Owner**:
- Issues #1-17 (all implementation issues)

**Collaborative Issues**:
- All issues require both agents:
  - Sarah implements
  - Alex writes tests and validates

### By Milestone

| Milestone | Lead | Support |
|-----------|------|---------|
| #1: Data Pipeline | Sarah | Alex (tests) |
| #2: Feature Engineering | Sarah | Alex (validation) |
| #3: ML Models | Sarah | Alex (model tests) |
| #4: Model Serving | Sarah | Alex (integration tests) |
| #5: API | Sarah | Alex (API tests) |
| #6: Utilities | Sarah | Alex (unit tests) |
| #7: Scripts & Testing | Alex ⭐ | Sarah (support) |

## 🔄 Workflow

### 1. Issue Assignment
```bash
# Sarah takes implementation issue
# Creates feature branch
git checkout -b feature/issue-14-constants-config
```

### 2. Implementation
```bash
# Sarah implements feature
# Follows coding standards
# Adds docstrings and type hints
```

### 3. Testing
```bash
# Alex reviews implementation
# Writes comprehensive tests
# Ensures coverage >70%
```

### 4. Code Review
```bash
# Both review each other's work
# Sarah: Implementation review
# Alex: Test coverage review
```

### 5. Merge
```bash
# Both approve
# CI/CD passes
# Merge to main
```

## 📊 Current Assignments

### 🚀 This Sprint (Week 1-2)

**Sarah (ML/Backend)**:
1. Issue #14: Constants & Configuration ⭐ **IN PROGRESS**
2. Issue #15: Logging Setup
3. Issue #1: Yahoo Finance Collector

**Alex (QA)**:
1. Issue #18: Test Suite Setup ⭐ **IN PROGRESS**
2. Write tests for #14 (Constants)
3. Write tests for #15 (Logging)

### 📅 Next Sprint (Week 3-4)

**Sarah**:
- Issues #2-3: Data Pipeline completion
- Issue #4: Technical Indicators

**Alex**:
- Data pipeline tests
- Feature engineering validation tests

## 📈 Progress Tracking

Track progress on:
- **Project Board**: https://github.com/users/kaangermiyann/projects/2
- **Milestones**: https://github.com/kaangermiyann/nova_finance/milestones
- **Issues**: https://github.com/kaangermiyann/nova_finance/issues

## 🎯 Success Criteria

### Weekly Goals
- [ ] All assigned issues completed
- [ ] Code coverage >70%
- [ ] All tests passing
- [ ] Code reviews complete
- [ ] Documentation updated

### Sprint Goals
- [ ] Milestone completed
- [ ] No critical bugs
- [ ] Performance targets met
- [ ] Clean code quality metrics

## 💬 Communication

### Daily Stand-up (10:00 AM)
- What did I do yesterday?
- What will I do today?
- Any blockers?

### Code Review Guidelines
- Be constructive and respectful
- Focus on code quality, not person
- Provide specific, actionable feedback
- Approve when standards are met

### Collaboration Points
- Sarah writes testable code
- Alex provides early feedback on testability
- Both participate in design discussions
- Share knowledge and best practices

---

**Last Updated**: 2024-12-14
**Team Size**: 2 agents
**Status**: Active Development
