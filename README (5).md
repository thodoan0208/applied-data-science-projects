# 03 | A/B Testing and Causal Uplift Analysis
**Decision:** should a retention or growth intervention be launched, and which users may benefit most?

Randomised synthetic experiment (16,000 users), 50/50 assignment, continuous outcome, pretreatment covariates. No real users or recorded business lift.
1. Predeclare KPI, unit of randomisation, significance level 0.05, power 0.80, MDE 0.5, assumed SD 6. Normal approximation: n per arm = 2σ²(zα/2 + zβ)²/δ².
2. Sample-ratio mismatch (SRM) chi-square test: investigate mismatch, not proof of perfect assignment.
3. Estimate treatment-control mean difference with Welch's test and approximate 95% CI.
4. CUPED: Y_adj = Y − θ(X−mean(X)), θ = Cov(Y,X)/Var(X). X is measured before treatment. Compare squared standard errors.
5. Split train/test before uplift fitting. T-learner fits separate outcome models in each arm; predicted uplift = μ1(x)−μ0(x).
6. Evaluate holdout ranking using inverse-propensity-weighted gain with known assignment probability 0.5; Qini-style excess area above random targeting. Not an individual treatment-effect validation.

```bash
python main.py
```
Demo: 2,261 users/arm under power assumptions; raw effect 1.887; CUPED effect 1.924; SE² reduction 52.2%; held-out excess gain area 0.388. Outcome units are simulated.

![Synthetic uplift curve](results/uplift.png)

**Limitations:** no multiplicity adjustment for multiple metrics, no cost guardrail, no interference/attrition in simulation; CUPED CI uses large-sample approximation. Real rollout requires experiment quality checks, guardrails, economic incremental value, and confidence intervals for uplift ranking.
