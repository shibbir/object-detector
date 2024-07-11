import simple_image_download.simple_image_download as simp

def download_images():
    downloader = simp.Downloader(extensions={'.jpg', '.jpeg'})

    keywords = ["bicycle", "autobahn entry sign", "autobahn exit sign", "give way sign"]

    for kw in keywords:
        downloader.directory = "custom_datasets/simple_images/"
        downloader.download(kw.replace(" ", "+"), limit=30)

if __name__ == '__main__':
    download_images()
