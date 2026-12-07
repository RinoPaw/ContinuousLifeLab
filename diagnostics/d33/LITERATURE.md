# Pre-run targeted literature
- Recurrent Concept Drifts on Data Streams (IJCAI 2024), https://ijcai.org/proceedings/2024/888 : retain and recognize previous concepts.
- Handling concept drift via model reuse (Machine Learning, 2019), https://doi.org/10.1007/s10994-019-05835-w : model reuse and sliding-window controls.
- An on-line weighted ensemble of regressor models to handle concept drifts (2014/2015), https://www.sciencedirect.com/science/article/pii/S0952197614002437 : reuse regression models in recurring scenarios.
- Dynamic continuous progressive neural networks for evolving streaming time series (2026), https://doi.org/10.1007/s10618-026-01213-y : growing temporal models and freezing previous knowledge.
Abstract-level review, not a reproduction. Hypothesis: finite snapshot memory improves post-recurrence error relative to rebuilding, at equal proposal-count cap. Compare fixed rich features with/without snapshots as well. Observe prediction loss, memory overhead and recovery delay. No environment label or change-point input to learner.
