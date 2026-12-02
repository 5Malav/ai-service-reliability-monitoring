1.) Environment setup

Open vs code terminal....
step :- pin the python's version for this project.
run :- python3 --version to verify current python's version.
run :- pyenv local 3.11.9
run :- python3 -- version to verify it


step:- create a project folder.

run :- mkdir -p ~/projects

run :- cd ~/projects ( to enter in project folder so anything we do will stay in this folder)
(Makes a parent folder for all your projects and moves into it)

step:- create a repository named:- ai-service-reliability-monitoring on Github first and then clone the repository.

run :- git clone https://github.com/5Malav/ai-service-reliability-monitor.git

step:- move into the github repository folder.

run:- cd ai-service-reliability-monitoring

run :- ls -a (output will be:  .     ..      .git)

run :- git remote -v
output :- malavjoshi@Mac ai-service-reliability-monitoring % git remote -v
origin  https://github.com/5Malav/ai-service-reliability-monitoring.git (fetch)
origin  https://github.com/5Malav/ai-service-reliability-monitoring.git (push)

Step :- Now create the environment

run:- python3 -m venv venv

Activate it....

run :- source venv/bin/activate

Upgrade pip...

run :- python -m pip install --upgrade pip

run :- git status

Made a mistake with enviornment name so run this...
deactivate
rm -rf venv
python3.11 -m venv .venv
source .venv/bin/activate
which python
python -m pip install --upgrade pip

Step:- add .gitignore and README.md file in our folder. 
should have been done while creating the repository

In .gitignore add......
# virtual environments
.venv/
venv/

# python cache
__pycache__/
*.pyc
.pytest_cache/

# secrets
.env

# editor / mac
.vscode/
.DS_Store

# logs
*.log

Step :- commit files to github...

git add .gitignore README.md
git commit -m "Initial setup: gitignore and README"
git push -u origin main

-u links our local main to GitHub's main, so from now on plain git push is enough.

step:- create requirements.txt to install libraries

fastapi>=0.115 ----Our web framework: endpoints, request handling, and auto docs at /docs
uvicorn[standard]>=0.30 ----The server that listens on port 8000 and hands requests to FastAPI. [standard] adds faster extras
pydantic>=2.7 ---- Checks incoming data (e.g. the question isn't empty)
prometheus-client>=0.20 ----Creates our counters and histograms, and serves them at /metrics
pytest>=8.0 ---Runs our tests
httpx>=0.27 --- HTTP client that FastAPI's TestClient uses under the hood

After this...

run :- pip install -r requirements.txt

then run:- pip list (just to make sure all the necessary libraries are installed or not.)

In terminal test that everything imports:

run in terminal :- python -c "import fastapi, uvicorn, pydantic, prometheus_client, pytest, httpx; print('all imports OK')"
output should be :- all imports OK

sub step-1.4 starting folders + push

run :- mkdir app tests
touch app/__init__.py tests/__init__.py

Save and send
git add .
git status
git commit -m "Step 1: project structure and dependencies"
git push