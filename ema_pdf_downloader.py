import requests
import os
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import time

FAILED_LOG = "permanently_failed_downloads.txt"

def log_permanent_failure(url, reason=None, log_file=FAILED_LOG):
    try:
        with open(log_file, "a", encoding="utf-8") as lf:
            ts = time.strftime("%Y-%m-%d %H:%M:%S")
            entry = f"{ts} | {url}"
            if reason:
                entry += f" | {reason}"
            lf.write(entry + "\n")
    except Exception:
        print(f"  > WARNING: Failed to write to failure log for {url}")

def make_request_with_retry(
    session,
    url,
    max_retries=12,
    backoff_factor=1.2,
    initial_wait=10
):
    current_wait = initial_wait
    
    for attempt in range(max_retries):
        try:
            response = session.get(url)
            response.raise_for_status() 
            return response

        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 429:
                print(f"  > WARNING: Got 429 Error (Too Many Requests) for {url}.")
                
                retry_after = e.response.headers.get("Retry-After")
                if retry_after:
                    try:
                        wait_time = int(retry_after)
                        print(f"  > Server requested a wait of {wait_time} seconds.")
                    except ValueError:
                        print(f"  > Server sent complex Retry-After header. Defaulting to {current_wait}s wait.")
                        wait_time = current_wait
                else:
                    wait_time = current_wait
                    print(f"  > No Retry-After header. Waiting {wait_time} seconds.")
                
                if attempt + 1 < max_retries:
                    print(f"  > Retrying (Attempt {attempt + 2}/{max_retries})...")
                    time.sleep(wait_time)
                    current_wait = int(current_wait * backoff_factor)
                else:
                    print(f"  > FAILED: Gave up on {url} after {max_retries} attempts.")
                    raise e
            
            else:
                print(f"  > FAILED: HTTP Error {e.response.status_code} for {url}.")
                raise e

        except requests.exceptions.RequestException as e:
            print(f"  > FAILED: Network error ({e}). Waiting {current_wait}s to retry.")
            if attempt + 1 < max_retries:
                time.sleep(current_wait)
                current_wait = int(current_wait * backoff_factor)
            else:
                print(f"  > FAILED: Gave up on {url} after {max_retries} network errors.")
                raise e
                
    raise Exception(f"Failed to download {url} after all retries.")


def download_product_info(
    page_url, 
    session, 
    polite_pause_s=10, 
    print_info=False
):

    base_url = "https://www.ema.europa.eu"
    parent_dir = "ALL_PDF_DOWNLOADS"
    
    try:
        drug_name = urlparse(page_url).path.strip("/").split("/")[-1]
        if not drug_name:
            drug_name = "ema_download"
        folder_name = os.path.join(parent_dir, drug_name)
    except Exception:
        folder_name = os.path.join(parent_dir, "ema_product_information")
        
    os.makedirs(folder_name, exist_ok=True)
    if print_info:
        print(f"Saving files to folder: ./{folder_name}/")

    try:
        if print_info:
            print(f"Fetching page: {page_url}")
        
        response = make_request_with_retry(session, page_url)
        time.sleep(10)

        soup = BeautifulSoup(response.text, "html.parser")

        pdf_links = set()
        
        for link in soup.find_all("a", href=True):
            href = link["href"]
            if href.endswith(".pdf") and "/documents/product-information/" in href:
                full_pdf_url = urljoin(base_url, href)
                pdf_links.add(full_pdf_url)

        if not pdf_links and print_info:
            print("\nWARNING: No 'Product Information' PDF links were found.")
            return

        print(f"\nFound {len(pdf_links)} PDF(s). Starting download...")

        for i, pdf_url in enumerate(pdf_links):
            try:
                pdf_name = pdf_url.split("/")[-1]
                save_path = os.path.join(folder_name, pdf_name)

                if os.path.exists(save_path) and print_info:
                    print(f"({i+1}/{len(pdf_links)}) SKIPPING {pdf_name} (already exists).")
                    continue

                if print_info:
                    print(f"({i+1}/{len(pdf_links)}) Downloading {pdf_name}...")
                
                pdf_response = make_request_with_retry(session, pdf_url)

                with open(save_path, "wb") as f:
                    f.write(pdf_response.content)
                if print_info:
                    print(f"  > Successfully saved to {save_path}")

                time.sleep(10)
            except Exception as e:
                print(f"  > PERMANENTLY FAILED to download {pdf_url}: {e}")
                log_permanent_failure(pdf_url, reason=str(e))
                
                
        print("\nDownload complete.")

    except Exception as e:
        print(f"Error processing page {page_url}: {e}")
        log_permanent_failure(page_url, reason=str(e))
        print("Moving to next URL.")


def call_downloader_for_urls_in_file(
    file_path,
    session,
    polite_pause_s=10
):
    try:
        with open(file_path, "r") as f:
            urls = [line.strip() for line in f if line.strip()]
        
        total_urls = len(urls)
        print(f"Found {total_urls} URLs in file.")
        
        for i, url in enumerate(urls):
            ts = time.strftime("%Y-%m-%d %H:%M:%S")
            print(f"\n[{ts}] Processing URL {i+1}/{total_urls}: {url}")
            
            download_product_info(url, session, polite_pause_s, print_info=True)
            
            print(f"URL {i+1} processed.")
            print("-" * 50)

    except FileNotFoundError:
        print(f"File not found: {file_path}")
    except Exception as e:
        print(f"An error occurred while reading the file: {e}")

if __name__ == "__main__":
    POLITE_PAUSE_S = 10
    
    session = requests.Session()
    session.headers.update({
        'User-Agent': 'My-Data-Downloader-Script/1.0 (contact@my-email.com)'
    })
    
    print("--- EMA Product Information PDF Downloader (Robust Version) ---")
    print(f"NOTE: A polite pause of {POLITE_PAUSE_S} seconds will be added between *every* request.")
    print("Example URL: https://www.ema.europa.eu/en/medicines/human/EPAR/comirnaty\n")
    print("Choose option: 1) Single URL  2) Multiple URLs from file")
    
    choice = input("Enter 1 or 2: ").strip()
    
    if choice == "1":
        url = input("Enter the full EMA drug page URL: ").strip()
        if url:
            download_product_info(url, session, POLITE_PAUSE_S, print_info=True)
            
    elif choice == "2":
        file_path = "all_medicines_links.txt"
        if file_path:
            call_downloader_for_urls_in_file(file_path, session, POLITE_PAUSE_S)
            
    else:
        print("Invalid choice. Please enter 1 or 2.")
        
    print("\nScript finished.")

