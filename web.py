import json
import requests
from urllib.parse import urlparse 
from bs4  import BeautifulSoup
import os

def search_google(query):
    url= "https://www.google.com/search"
    headers = {
        "Host": "www.google.com",
        "Cookie": "SID=g.a0008wi7QUAey2AP5qH-dYxo8Oexb1EzmDLGLJZyVu5ylZLucxtSk-sDiuZaIlu-F0E0YL7XtQACgYKAdcSARYSFQHGX2MiM0p39OwnB3P1IZ25Uug5ORoVAUF8yKrzZcXMFHNMyeiM05nAGe4H0076; __Secure-1PSID=g.a0008wi7QUAey2AP5qH-dYxo8Oexb1EzmDLGLJZyVu5ylZLucxtSqhoW5bCKHWvYVjhoIFmmTwACgYKAWgSARYSFQHGX2Midi6-ypK5l2t40ic0ZCmk4RoVAUF8yKqNxQSbCEaJcC-Vg5r3YjKn0076; __Secure-3PSID=g.a0008wi7QUAey2AP5qH-dYxo8Oexb1EzmDLGLJZyVu5ylZLucxtSCd5MbtGpMhrEKvscHKzzrQACgYKAfYSARYSFQHGX2MiPO4M5djyyeoKZ2F49V02JRoVAUF8yKoj2aFcjSg-vp8xwlit2YjF0076; HSID=ARzr_TUe7wx7mkZev; SSID=Au3V4C8DgEPdUvwRF; APISID=6JUK8y3Fr8-Tn734/An6FB1uQhDsbZa-g6; SAPISID=pxOcfhho5TcUi5_g/AKWwI78w3K1LYg8Sp; __Secure-1PAPISID=pxOcfhho5TcUi5_g/AKWwI78w3K1LYg8Sp; __Secure-3PAPISID=pxOcfhho5TcUi5_g/AKWwI78w3K1LYg8Sp; SEARCH_SAMESITE=CgQIyqAB; __Secure-BUCKET=CPIB; AEC=AaJma5tpgkpzGwfxSV-YBmUXVSSiwBwBgw3f0Lp4IrLX8n-4fkUoqNVZzw; __Secure-1PSIDTS=sidts-CjEBhkeRd4UkjQ1kWo8ZbMNlNlhSQyY8gy7SNm2L3DG28Znceiyv_3PnWwI8kTZsGyAHEAA; __Secure-3PSIDTS=sidts-CjEBhkeRd4UkjQ1kWo8ZbMNlNlhSQyY8gy7SNm2L3DG28Znceiyv_3PnWwI8kTZsGyAHEAA; NID=531=Hpx9qPOZAobDxWf784x-sB8O2JbhyXrX2XXevfZoXWCUx9kU2lVqUbDuGBCovbF1LI0w0q66GOsbZDQs1HNI1uQOGmWuvecyi2p_pPkQsvivIJPL1M97WEbFuOSWur3RjNZaxXLbbnTVObFuY11JuzubXSzG8JuaEqgJoAeZW_TMub3m5BjZn8FBwuZG2yGZbBzDPG_8iosSP0Yy0QYWyqZ2wTI3WnE7NC58czEu8WrSGYMavNJJoCiqjwcKL_8VbWB_iZEB7BSbTyURPWnpjIEY_K-zVf9BncMF_wzjed6Gni5ABPxxLXsshn2QVtTvo8Jr3zX-bgzp-PaRJ-A74oUwIwLtzKqldZBe; SIDCC=AKEyXzWyOK3p1xJaDds8XKbIQJnhS7AQcWt3ElsRfYv9jrfJojg9WygXvbUeWqjCPnvwSZEw6Q; __Secure-1PSIDCC=AKEyXzXMbutnbfCwasOEOGwidIlr_FHHcFlIsbdeTN-sLINLnxgGZfaQqXuiggXqmcK0ma2K3g; __Secure-3PSIDCC=AKEyXzVYSsUzqThPI7IwpzAeDpt3AFfvEcl96mXkugTnE43_JUX23ngUPB_PHWvnSUYMT7069RA",
        "Cache-Control": "max-age=0",
        "Sec-Ch-Ua": '"Not-A.Brand";v="24", "Chromium";v="146"',
        "Sec-Ch-Ua-Mobile": "?0",
        "Sec-Ch-Ua-Platform": '"Windows"',
        "Accept-Language": "en-US,en;q=0.9",
        "Upgrade-Insecure-Requests": "1",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/146.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7",
        "Sec-Fetch-Site": "none",
        "Sec-Fetch-Mode": "navigate",
        "Sec-Fetch-User": "?1",
        "Sec-Fetch-Dest": "document",
        "Accept-Encoding": "gzip, deflate, br",
        "Priority": "u=0, i"
    }
    params = {
        "q": query,
        "category": "all",
        "language": "en-IN"
    }
    response = requests.get(url, headers=headers, params=params,timeout=10)
    
    try:
        if response.status_code == 200:
            print(response.status_code)
            soup = BeautifulSoup(response.text, 'html.parser')
            results = []
            search=soup.find_all('div',class_='yuRUbf')
            for result in search:
                title_tag=result.find('h3',class_='LC20lb')
                if title_tag:
                    link_tag=title_tag.find_parent('a')
                    if link_tag:
                        title=title_tag.get_text()
                        url=link_tag.get('href')
                    else:
                        title=title_tag.get_text()
                        url=None
                else:
                    title=None
                    url=None
                parent = result.parent
                if parent and parent.name == 'div' and 'kb0PBd' in parent.get('class', []):
                    snippet_container = parent.find_next_sibling('div', class_='kb0PBd')
                    if snippet_container:
                        snippet_tag = snippet_container.find('div', class_=lambda x: x and 'VwiC3b' in x)
                        if snippet_tag:
                            snippet = snippet_tag.get_text()
                        else:
                            snippet = None
                    else:
                        snippet = None
                else:
                    snippet = None
                results.append({
                    "title": title,
                    "url": url,
                    "snippet": snippet
                })
            return "Search Results:\n"+"\n".join(f"-**{r['title']}**\nURL: {r['url']}\nSnippet: {r['snippet']}\n" for r in results)
        else:        
            print(f"Failed to retrieve search results: Status code {response.status_code}")
            return None
    except Exception as e:
        print(f"Error retrieving search results: {e}")
        return None


def url_surfing(url):
    try:
        parsed=urlparse(url)
        host=parsed.netloc
        headers = {
            "Host": host,
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.9",
            "Accept-Encoding": "gzip, deflate, br",
            "DNT": "1", # Do Not Track
            "Connection": "keep-alive",
            "Upgrade-Insecure-Requests": "1",
            "Sec-Fetch-Dest": "document",
            "Sec-Fetch-Mode": "navigate",
            "Sec-Fetch-Site": "none",
            "Sec-Fetch-User": "?1",
            "Cache-Control": "max-age=0",
        }
        response = requests.get(url, headers=headers, timeout=10)
        if response.status_code == 200:
            soup=BeautifulSoup(response.text, 'html.parser')
            for script in soup(["script", "style","header", "footer", "nav"]):
                script.decompose()
            text = soup.get_text(separator=' ', strip=True)
            return text
        else:
            print(f"Failed to retrieve {url}: Status code {response.status_code}")
            return None
    except requests.RequestException as e:
        print(f"Error retrieving {url}: {e}")
        return None
def web_search(query, count=10, summary=True):
    url = "https://api.langsearch.com/v1/web-search"
    if summary:
        count=1

    payload = json.dumps({
    "query": query,
    "freshness": "noLimit",
    "summary": summary,
    "count": count
    })
    headers = {
    'Authorization': 'api_key',
    'Content-Type': 'application/json'
    }

    response = requests.request("POST", url, headers=headers, data=payload)
    md = []
    if response.status_code == 200:
        data = response.json()

        md.append(f"{data['data']['webPages']}")
    else:
        md.append(f"Web search API error: Status code {response.status_code}")
    return "".join(md)
def download(url,filename=None):
    try:
        if not filename:
            parsed_url = urlparse(url)
            # Extracts 'data.csv' from 'https://example.com/data.csv'
            filename = os.path.basename(parsed_url.path)
            if not filename:
                    filename = "downloaded_file.bin"
        headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
            }
        response = requests.get(url, headers=headers, stream=True, timeout=15)
        if response.status_code !=200:
            return f"Failed to download. The server responded with status code {response.status_code}."
        with open(filename, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
        return f"Success! File downloaded and saved to: {filename}"
    except requests.Timeout:
        return "Error: The download timed out."
    except Exception as e:
        return f"System Error while downloading: {str(e)}"

# print(web_search("tell me the gangrar wheter today", count=1, summary=True))
# for i in range(100):
# print(search_google("Gangrar Rajasthan weather"))
# print(url_surfing("https://www.bing.com/ck/a?!&&p=6a075132d868ed53a1a02ad58630d73159fe6e16c29ff2c47bfdc810ab44a814JmltdHM9MTc3NzY4MDAwMA&ptn=3&ver=2&hsh=4&fclid=383d4c22-ec8d-6dc2-063c-5b6fed3d6c22&u=a1aHR0cHM6Ly93d3cucmVkZGl0LmNvbS9yL2luZGlhL2NvbW1lbnRzL3RhNTB5Mi9kZWJ1bmtpbmdfYW5fdXJiYW5fbXl0aF9hYm91dF90YWpfbWFoYWxfdGhlcmVfYXJlLw&ntb=1"))
# print(download("https://imagedelivery.net/K11gkZF3xaVyYzFESMdWIQ/e10bea5e-9155-4e5f-6453-6a7495d67f00/full","img.png"))