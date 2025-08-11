import ssl
import socket
from datetime import datetime
import requests
from bs4 import BeautifulSoup

def ssl_certificate_details(hostname):
    context = ssl.create_default_context()
    try:
        ip = socket.gethostbyname(hostname)

        with socket.create_connection((hostname, 443), timeout=5) as sock:
            with context.wrap_socket(sock, server_hostname=hostname) as ssock:
                cert = ssock.getpeercert()
                valid_from = datetime.strptime(cert['notBefore'], "%b %d %H:%M:%S %Y %Z")
                valid_until = datetime.strptime(cert['notAfter'], "%b %d %H:%M:%S %Y %Z")
                protocol = ssock.version()

        return {
            'IP Address': ip,
            'Valid From': valid_from,
            'Valid Until': valid_until,
            'SSL Protocol': protocol
        }

    except socket.gaierror:
        print(f"DNS resolution failed for {hostname}")
    except Exception as e:
        print(f"Error connecting to {hostname}: {e}")

    return None

def fetch_website_info(url):
    try:
        if not url.startswith("http"):
            url = "https://" + url
        response = requests.get(url, timeout=5)
        soup = BeautifulSoup(response.text, "html.parser")

        title = soup.title.string.strip() if soup.title else "N/A"
        description_tag = soup.find("meta", attrs={"name": "description"})
        description = description_tag["content"].strip() if description_tag else "N/A"

        return {
            "Website Title": title,
            "Website Description": description
        }
    except Exception:
        return {
            "Website Title": "N/A",
            "Website Description": "N/A"
        }

def print_info(ssl_info, website_info):
    if not ssl_info:
        print("No SSL details available.")
        return

    print("SSL Certificate Details:")
    print(f"IP Address: {ssl_info['IP Address']}")
    print(f"Valid From: {ssl_info['Valid From']}")
    print(f"Valid Until: {ssl_info['Valid Until']}")
    print(f"SSL Protocol: {ssl_info['SSL Protocol']}\n")

    print("Website Info:")
    print(f"Title: {website_info['Website Title']}")
    print(f"Description: {website_info['Website Description']}")

if __name__ == "__main__":
    domain = input("Enter domain: ").strip()
    ssl_info = ssl_certificate_details(domain)
    website_info = fetch_website_info(domain)
    print_info(ssl_info, website_info)
