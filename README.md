# Object Detector Web

## Configuring Cloudinary
This application requires [Cloudinary](https://cloudinary.com/), which is a Software-as-a-Service (SaaS) solution for managing media assets in the cloud. Just signup for a free account. After signing up you will find your configuration parameters in cloudinary management [console.](https://cloudinary.com/console)

## Environment variables for local development

> Create a .env file and adjust the following environment variables. DONOT include the file in the source control.

```bash
VITE_OBJECT_DETECTOR_SERVICE_URL=<value>
```

## Install dependencies and bootstrap the application
> You need to have [pNpM](https://pnpm.io) installed on your machine before running the followings:

```bash
# install dependencies
$ pnpm install

# start the application
$ pnpm start
```
