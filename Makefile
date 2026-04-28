# Variables
PYTHON = python
VENV = .venv
PIP = $(VENV)\Scripts\pip
UVICORN = $(VENV)\Scripts\uvicorn

.PHONY: setup run clean

# Step 1: Full Setup
setup:
	$(PYTHON) -m venv $(VENV)
	$(PIP) install -r requirements.txt
	@echo "Setup complete. Use 'make run' to start the server."

# Step 2: Run the Server
run:
	$(UVICORN) app:app --reload --port 8000

# Optional: Clean up environment
clean:
	rmdir /s /q $(VENV)