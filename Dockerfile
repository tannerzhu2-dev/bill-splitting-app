# Docker downloads image of Python 3.12 (smaller)
# Dockerfiles always being with a base
FROM python:3.12-slim


# mkdir /code folder  + cd into it 
WORKDIR /code

# copy requirements.txt from laptop to container
# syntax: COPY <laptop> <to Container> .
# Note: . mean this current folder [/code for this case]
# RUN: happens once, at BUILD time: installs packages into the image
# --no-cache-dir skips saving pip's download files
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# copy app/ folder into /code/app
COPY app ./app

# same meaning as uvicorn app.main:app --host 0.0.0.0 --port 8000
# Note: app.main:app ~ select file app.main and app is the variable
#       host 0.0.0.0 ~ network assresses to accecpt request form outside container
#                      (0.0.0.0) mean anywhere
#       port 8000    ~ which port to listen   
# CMD: happens every time a container STARTS: launches the server
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]


# Notes for run:
#        docker build -t bill-splitting-api . 
#        Syntax: docker build [-t ~ nametag] [. ~ build this dockerfile in this folder]
#
#        docker run --rm -p 8000:8000 bill-splitting-api
#        Syntax: docker run [--rm ~ delete container when stop] [-p 8000:8000 ~ connects laptop's port : container's port]