import simple_image_download.simple_image_download as simp

def download_images():
    downloader = simp.Downloader(extensions={'.jpg', '.jpeg'})

    keywords = ["cycle road sign", "autobahn entry sign", "autobahn exit sign", "give way sign"]

    for kw in keywords:
        downloader.directory = "images/"
        downloader.download(kw.replace(" ", "+"), limit=5)

if __name__ == '__main__':
    download_images()
