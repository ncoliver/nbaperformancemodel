SHELL := /bin/bash

# Fail early if Kaggle creds are missing
KAGGLE_OK := $(or $(and $(KAGGLE_USERNAME),$(KAGGLE_KEY)),$(wildcard $(HOME)/.kaggle/kaggle.json),$(wildcard $(KAGGLE_CONFIG_DIR)/kaggle.json))
ifeq ($(strip $(KAGGLE_OK)),)
$(warning Kaggle credentials not found. Set KAGGLE_USERNAME/KAGGLE_KEY or place kaggle.json in ~/.kaggle (chmod 600).)
endif

.PHONY: install test lint format all

install:
	pip install --upgrade pip && \
		pip install -r requirements.txt
	mkdir -p data
	kaggle datasets download -d vivovinco/19912021-nba-stats -p data --unzip
	kaggle datasets download -d shivamkumar121215/nba-stats-dataset-for-last-10-years -p data --unzip
	

test:
	# Run tests with coverage for the entire repo
	python -m pytest -vv --cov=. test_preprocessing.py

lint:
	# Lint all Python files in the root and utils folder
	pylint --disable=R,C *.py utils/*.py

format:
	# Format both root-level and utils folder Python files
	black *.py utils

all: install lint test
