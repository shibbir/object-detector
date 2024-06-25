# Object Detector Service

## Configuring Cloudinary
This application requires [Cloudinary](https://cloudinary.com/), which is a Software-as-a-Service (SaaS) solution for managing media assets in the cloud. Just signup for a free account. After signing up you will find your configuration parameters in cloudinary management [console.](https://cloudinary.com/console)

## Environment variables for local development

> Create a .env file and adjust the following environment variables. DONOT include the file in the source control.

```bash
CLOUDINARY_URL=<value>
```

## Install dependencies and bootstrap the application
> You need to have [Python 3.11](https://www.python.org) installed on your machine before running the followings:

```bash
# install dependencies
$ pip install -r requirements.txt

# start the application
$ fastapi dev server.py
```
