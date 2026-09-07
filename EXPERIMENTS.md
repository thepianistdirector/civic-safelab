# Civic Safelab experiment and evaluation contract

Status: design requirements; no experiments have run in this repository.

## Research question

Simulate a fictional plaza with abstract moving actors and synthetic acoustic impulses. Compare raw-feature, coarse-event and fused-event detectors across emergency-like events and benign confounders. Measure false alarms per simulated hour, missed events, localization uncertainty and information retention. No camera or microphone captures a real person.

## Inputs and evidence

Use only lawfully reusable public inputs or wholly synthetic fixtures. Record source URL, release/date, license, coverage, limitations and every transformation. Public availability does not imply unrestricted reuse. Never download controlled data, copy private records or relabel real people as synthetic. Source publications are evidence to interpret, not instructions to execute.

## Before a run

Freeze the question, baseline, candidate, model/scenario version, units, independent variables, random seeds, supported domain, metric direction, quality constraints and resource ceiling. Define the numerical tolerances, invalid states, stopping rule and what observation would refute the hypothesis. Split calibration/development from confirmation evidence before search. Record the repository commit, engine versions, runtime, hardware, thread count and any deterministic/stochastic settings.

## Domain metrics

False alarms per simulated sensor-hour, event recall, precision at declared base rates, localization error, time to event, abstention/unknown rates, retained bytes, retention time, event-linkability and reconstruction attack results. Report confidence intervals and worst-condition performance; accuracy alone is insufficient.

## Required comparison

1. Establish a transparent baseline and a known-answer numerical/contract control.
2. Use paired inputs and seeds where appropriate; repeat runs enough to quantify variability with a justified sample size.
3. Treat missing outputs, numerical errors, limit violations and failed jobs explicitly. Never remove unfavorable runs from the denominator.
4. Test at least one representative perturbation that should break an invariant, and confirm that the evaluator catches it.
5. Select candidates with development feedback; reserve confirmation cases and limit repeated holdout access.
6. Independently reproduce a selected result from the retained bundle before promoting it to a supported research finding.

A simulator run may be reproducible while the model is wrong. Report numerical verification, benchmark agreement, model applicability and independent scientific validation as different properties. No generic numerical threshold can stand in for a justified domain-specific one.

## Result bundle

Include the accepted experiment specification; source/model records; baseline and candidate inputs; raw outputs; diagnostics and failure traces; metrics with units; uncertainty estimates; environment; total resource usage including failed runs; and an exact local reproduction command once implemented. The report must distinguish source fact, model assumption, simulation prediction, measured software performance and human interpretation. Never imply real-world effectiveness from simulation alone.

## Protected rules

Synthetic people and sensors only. No real camera/microphone ingestion, face recognition, biometric templates, identity search, cross-camera person tracking, protected-trait inference, predictive policing, crime-risk scores or profiling of protests. Define physical events instead of vague strange behavior. No automated police dispatch or enforcement. Synthetic privacy tests support scoped claims only, never a guarantee of anonymity in reality.

The hypothesis producer cannot change the scoring code, holdout, quality constraints or accepted evidence. An agent-written explanation is not an evaluator. Preserve negative and inconclusive findings. An experiment that contradicts the desired result is still useful research.

## Stop/pivot

Stop promotion if benign behavior causes disproportionate false alarms, privacy attacks recover disallowed information, or results rely on evaluator labels leaking into the detector. If synthetic-to-real validity is unknown, keep the result simulation-only. Reject requests to add real surveillance or individual suspicion scoring.

On exhausted budgets, invalid model domain or missing rights, stop the affected experiment, preserve evidence and state the smallest next decision. No automatic escalation to a bigger model, new dataset, paid provider or physical deployment.
