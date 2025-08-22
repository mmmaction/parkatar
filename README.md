# Parkatar

Your AI powered assistance to interact with amusement parks.
 
## Get started


Installation

```bash
python -m venv .env
source .env/Scripts/activate
pip install -r requirements.txt
```

Run app

```bash
chainlit run parkatar.py
# optionally add -w for auto reloading, but this is currently breaking the app on reloads
chainlit run parkatar.py -w
```

## Deploy app as container on AWS

see:
- https://github.com/Chainlit/cookbook/tree/main/aws-ecs-deployment
- https://ankushgarg.super.site/how-to-deploy-your-chatgpt-like-app-with-chainlit-and-aws-ecs

## Run app as container

```bash
# First build the docker image
docker build -t parkatar:latest .
# Verify
docker image ls
# Now run it
docker run -p 8080:8080 \
  -e AZURE_OPENAI_API_KEY=replace \ 
  -e AZURE_OPENAI_ENDPOINT=replace \
  parkatar:latest
```