from bs4 import BeautifulSoup
import json
import re
from curl_cffi import requests
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading
from curl_cffi import requests

def extract(html_content):

    def extract_real_url_from_bing_redirect(bing_url, title, idx):
        """
        Follow Bing redirect URL and extract the real destination URL from JavaScript
        """
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/146.0.0.0 Safari/537.36',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8',
                'Accept-Language': 'en-US,en;q=0.9',
                'Sec-Fetch-Site': 'none',
                'Sec-Fetch-Mode': 'navigate',
                'Sec-Fetch-User': '?1',
                'Sec-Fetch-Dest': 'document',
            }
            
            
            # Make request to Bing redirect URL
            response = requests.get(bing_url, headers=headers, impersonate="chrome110", allow_redirects=False, timeout=10)
            
            # Extract URL from JavaScript redirect
            # Pattern: var u = "https://actual-url.com/path";
            match = re.search(r'var u = "([^"]+)"', response.text)
            if match:
                real_url = match.group(1)
                return real_url
            
            # Fallback: try to find URL in href
            match = re.search(r'href="([^"]+)"', response.text)
            if match:
                url = match.group(1)
                return url
                    
        except Exception as e:
            with print_lock:
                print(f"[{idx}] ✗ Error: {e}")
        
        return bing_url  # Return original if extraction fails

    def process_result(result, idx):
        """
        Process a single search result and extract all data including real URL
        """
        result_data = {'position': idx}
        
        # Extract title and link
        title_elem = result.find('h2')
        if title_elem:
            link_elem = title_elem.find('a')
            if link_elem:
                result_data['title'] = link_elem.get_text(strip=True)
                bing_url = link_elem.get('href', '')
                result_data['bing_redirect_url'] = bing_url
                
                # Extract real URL from Bing redirect
                real_url = extract_real_url_from_bing_redirect(bing_url, result_data['title'], idx)
                result_data['url'] = real_url
        
        # Extract snippet/description
        caption = result.find('div', class_='b_caption')
        if caption:
            # Try to find the snippet paragraph
            snippet_elem = caption.find('p')
            if snippet_elem:
                result_data['snippet'] = snippet_elem.get_text(strip=True)
            else:
                # Fallback to caption text
                result_data['snippet'] = caption.get_text(strip=True)
        
        # Extract cite (display URL)
        cite_elem = result.find('cite')
        if cite_elem:
            result_data['display_url'] = cite_elem.get_text(strip=True)
        
        return result_data

    # Parse with BeautifulSoup
    soup = BeautifulSoup(html_content, 'html.parser')

    # Find all search result items (b_algo class contains organic results)
    search_results = soup.find_all('li', class_='b_algo')



    results = []

    # Use ThreadPoolExecutor to process results concurrently
    with ThreadPoolExecutor(max_workers=10) as executor:
        # Submit all tasks
        future_to_idx = {
            executor.submit(process_result, result, idx): idx 
            for idx, result in enumerate(search_results, 1)
        }
        
        # Collect results as they complete
        for future in as_completed(future_to_idx):
            try:
                result_data = future.result()
                if result_data:
                    results.append(result_data)
            except Exception as e:
                idx = future_to_idx[future]
                print(f"[{idx}] Exception occurred: {e}")

    # Sort results by position to maintain order
    results.sort(key=lambda x: x['position'])
    output_lines=[]
    output_lines.append(f"\nFound {len(results)} search results:\n")
    snip=[]
    for result in results:
        output_lines.append(f"\nPosition: {result.get('position')}")
        output_lines.append(f"Title: {result.get('title', 'N/A')}")
        output_lines.append(f"URL: {result.get('url', 'N/A')}")
        output_lines.append(f"Display URL: {result.get('display_url', 'N/A')}")
        output_lines.append(f"Snippet: {result.get('snippet', 'N/A')}")
        snip.append(result.get('snippet', ''))
    print("searching web")
    return "\n\nSnippets:\n" + "\n".join(f"- {s}" for s in snip)+"\n".join(output_lines) 


def bing_search(query):

    headers = {
        "Ect": "3g",
        "Sec-Ch-Ua": '"Not-A.Brand";v="24", "Chromium";v="146"',
        "Sec-Ch-Ua-Mobile": "?0",
        "Sec-Ch-Ua-Full-Version": "",
        "Sec-Ch-Ua-Arch": "",
        "Sec-Ch-Ua-Platform": "Windows",
        "Sec-Ch-Ua-Platform-Version": "",
        "Sec-Ch-Ua-Model": "",
        "Sec-Ch-Ua-Bitness": "",
        "Sec-Ch-Ua-Full-Version-List": "",
        "Sec-Ch-Prefers-Color-Scheme": "dark",
        "Accept-Language": "en-US,en;q=0.9",
        "Upgrade-Insecure-Requests": "1",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/146.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7",
        "Sec-Fetch-Dest": "document",
        "Sec-Fetch-Mode": "navigate",
        "Sec-Fetch-Site": "none",
        "Sec-Fetch-User": "?1",
    }

    params = {
        "q": query,
        "FORM": "HDRSC1",
    }

    # Impersonate Chrome browser with matching TLS fingerprint
    response = requests.get(
        "https://www.bing.com/search",
        headers=headers,
        params=params,
        impersonate="chrome110"  # This mimics Chrome's TLS fingerprint
    )

    return extract(response.text)
# print(bing_search("weather in Gangrar details"))