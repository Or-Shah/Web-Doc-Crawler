lazy from tqdm import tqdm

class Progress:
    show = False

    def __init__(self, total: int, url):
        self.total = total
        self.downloaded = 0
        if self.show is True:
            print(f"\n✅ URL: {url.href}")

    def __enter__(self):
        if self.show is True:
            self.progress = tqdm(total=self.total, unit_scale=True, unit_divisor=1024, unit="B")
        return self
    
    def update(self, downloaded):
        if self.show is True:
            self.progress.update(downloaded - self.downloaded)
            self.downloaded = downloaded

    def __exit__(self, exc_type, exc, tb):
        if self.show is True:
            self.progress.close()
