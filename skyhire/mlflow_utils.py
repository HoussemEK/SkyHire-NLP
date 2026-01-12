import mlflow
from typing import Dict, Any, Tuple, Callable
import spacy
from spacy.util import registry

@registry.loggers("mlflow_logger.v1")
def make_mlflow_logger(experiment_name: str, run_name: str = None, progress_bar: bool = False):
    def setup_logger(
        nlp: spacy.language.Language, 
        stdout: Any, 
        stderr: Any
    ) -> Tuple[Callable[[Dict[str, Any]], None], Callable[[], None]]:
        
        # Set experiment
        mlflow.set_experiment(experiment_name)
        
        # Start run if not already active
        active_run = mlflow.active_run()
        if not active_run:
            mlflow.start_run(run_name=run_name)
        
        # Log basic config
        mlflow.log_params(nlp.config.get("training", {}))
        mlflow.log_params(nlp.config.get("nlp", {}))

        def log_step(info: Dict[str, Any]):
            if info is not None:
                step = info.get("step", 0)
                score = info.get("score", 0.0)
                other_scores = info.get("other_scores", {})
                losses = info.get("losses", {})

                # Log main score
                mlflow.log_metric("score", score, step=step)
                
                # Log other metrics (f1, precision, recall etc)
                if isinstance(other_scores, dict):
                    for key, value in other_scores.items():
                        if isinstance(value, (int, float)):
                            mlflow.log_metric(key, value, step=step)
                
                # Log losses
                if isinstance(losses, dict):
                    for key, value in losses.items():
                        if isinstance(value, (int, float)):
                            mlflow.log_metric(f"loss_{key}", value, step=step)

        def finalize():
            if mlflow.active_run():
                mlflow.end_run()

        return log_step, finalize

    return setup_logger
