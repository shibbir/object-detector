# Autonomous Driving: Object Detection
> Group 2: Object Planning Control

## Configuring Cloudinary
This application requires [Cloudinary](https://cloudinary.com/), which is a Software-as-a-Service (SaaS) solution for managing media assets in the cloud. Just signup for a free account. After signing up you will find your configuration parameters in cloudinary management [console.](https://cloudinary.com/console)

## Environment variables for local development

> Create a .env file and adjust the following environment variables. DONOT include the file in the source control.

```bash
CLOUDINARY_URL=<value>
VITE_CLOUDINARY_CLOUD_NAME=<value>
```

## [Optional] Virtual Environment

## Install dependencies and bootstrap the application
> You need to have [Python 3.11](https://www.python.org), [Node.js](https://nodejs.org) and [pNpM](https://pnpm.io) installed on your machine before running the followings:

```bash
# install backend dependencies
$ pip install -r requirements.txt

# install frontend dependencies
$ pnpm install

# start the application
$ pnpm start
```
