import os
import sys
import click
from spacy.cli.train import train as spacy_train
from configparser import ConfigParser

# Default paths
BASE_CONFIG_PATH = "research/configs/spacy_config.cfg"
DEFAULT_OUTPUT_DIR = "assets/models"
DEFAULT_TRAIN_DATA = "data/cv_ner_format/train.spacy"
DEFAULT_DEV_DATA = "data/cv_ner_format/dev.spacy"

@click.command()
@click.option("--config", default=BASE_CONFIG_PATH, help="Path to base spaCy config.")
@click.option("--output", default=DEFAULT_OUTPUT_DIR, help="Output directory for the trained model.")
@click.option("--train-path", default=DEFAULT_TRAIN_DATA, help="Path to training data (.spacy).")
@click.option("--dev-path", default=DEFAULT_DEV_DATA, help="Path to dev data (.spacy).")
@click.option("--dropout", default=0.2, type=float, help="Dropout rate.")
@click.option("--lr", default=0.001, type=float, help="Learning rate.")
@click.option("--epochs", default=25, type=int, help="Maximum number of epochs.")
@click.option("--gpu-id", default=-1, type=int, help="GPU ID to use (-1 for CPU).")
@click.option("--batch-size", default=2000, type=int, help="Batch size (in words).")
@click.option("--accumulate-gradient", default=3, type=int, help="Gradient accumulation steps.")
@click.option("--mlflow-experiment", default=None, help="MLflow experiment name to log metrics.")
def train_ner(config, output, train_path, dev_path, dropout, lr, epochs, gpu_id, batch_size, accumulate_gradient, mlflow_experiment):
    """
    Train the SkyHire NER model using spaCy.
    """
    
    if not os.path.exists(config):
        click.echo(f"Error: Config file not found at {config}", err=True)
        sys.exit(1)

    # Resolve absolute paths
    train_abs = os.path.abspath(train_path)
    dev_abs = os.path.abspath(dev_path)
    
    if not os.path.exists(train_abs):
        click.echo(f"Error: Training data not found at {train_abs}", err=True)
        sys.exit(1)
        
    if not os.path.exists(dev_abs):
        click.echo(f"Error: Dev data not found at {dev_abs}", err=True)
        sys.exit(1)

    click.echo(f"🚀 Starting training with:")
    click.echo(f"   Config: {config}")
    click.echo(f"   Output: {output}")
    click.echo(f"   Train:  {train_abs}")
    click.echo(f"   Dev:    {dev_abs}")
    click.echo(f"   Params: Dropout={dropout}, LR={lr}, Epochs={epochs}")
    click.echo(f"   Batch:  Size={batch_size}, Accumulate={accumulate_gradient}")
    click.echo("-" * 40)

    # Overrides for spaCy config
    overrides = {
        "paths.train": train_abs,
        "paths.dev": dev_abs,
        "training.dropout": dropout,
        "training.optimizer.learn_rate": lr,
        "training.max_epochs": epochs,
        "training.batcher.size.start": 100, # Start small
        "training.batcher.size.stop": batch_size, # Grow to this
        "training.accumulate_gradient": accumulate_gradient,
    }

    if mlflow_experiment:
        from .mlflow_utils import make_mlflow_logger
        click.echo(f"📊 MLflow Enabled: Experiment='{mlflow_experiment}'")
        # Use flat dot-notation to correctly override nested config blocks
        overrides["training.logger.@loggers"] = "mlflow_logger.v1"
        overrides["training.logger.experiment_name"] = mlflow_experiment
        overrides["training.logger.run_name"] = f"ner_run_{os.path.basename(output)}"

    try:
        spacy_train(
            config_path=config,
            output_path=output,
            use_gpu=gpu_id,
            overrides=overrides
        )
        click.echo(f"✅ Training completed. Model saved to {output}/model-best")
    except Exception as e:
        click.echo(f"❌ Training failed: {e}", err=True)
        sys.exit(1)

if __name__ == "__main__":
    train_ner()
