#!/usr/bin/env python3
"""
M3U8 URL Scraper

This script scrapes HTML from a given URL and extracts M3U8 file URLs.
It can find M3U8 URLs embedded in the HTML content, JavaScript, or JSON data.
"""

import requests
import re
import json
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import sys
import argparse
import tkinter as tk
from tkinter import simpledialog, messagebox
import threading
import subprocess
import os
import platform


class M3U8Scraper:
    def __init__(self):
        self.session = requests.Session()
        # Set a realistic user agent to avoid blocking
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
    
    def fetch_html(self, url):
        """Fetch HTML content from the given URL."""
        try:
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            return response.text
        except requests.RequestException as e:
            print(f"Error fetching URL {url}: {e}")
            return None
    
    def find_m3u8_urls(self, html_content, base_url):
        """Find all M3U8 URLs in the HTML content."""
        m3u8_urls = set()
        
        # Pattern to match M3U8 URLs
        m3u8_pattern = r'https?://[^\s\'"<>]+\.m3u8(?:\?[^\s\'"<>]*)?'
        
        # Find M3U8 URLs in the raw HTML
        raw_matches = re.findall(m3u8_pattern, html_content, re.IGNORECASE)
        for match in raw_matches:
            # Clean up any trailing characters that might have been captured
            clean_url = re.sub(r'["\'\)\]\}]+$', '', match)
            m3u8_urls.add(clean_url)
        
        # Parse HTML with BeautifulSoup for more structured search
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # Look for M3U8 URLs in script tags (JavaScript)
        for script in soup.find_all('script'):
            if script.string:
                script_matches = re.findall(m3u8_pattern, script.string, re.IGNORECASE)
                for match in script_matches:
                    clean_url = re.sub(r'["\'\)\]\}]+$', '', match)
                    m3u8_urls.add(clean_url)
        
        # Look for M3U8 URLs in data attributes
        for element in soup.find_all(attrs={'data-src': True}):
            data_src = element.get('data-src', '')
            if '.m3u8' in data_src.lower():
                full_url = urljoin(base_url, data_src)
                m3u8_urls.add(full_url)
        
        # Look for M3U8 URLs in src attributes
        for element in soup.find_all(attrs={'src': True}):
            src = element.get('src', '')
            if '.m3u8' in src.lower():
                full_url = urljoin(base_url, src)
                m3u8_urls.add(full_url)
        
        # Look for JSON data that might contain M3U8 URLs
        json_pattern = r'\{[^{}]*\.m3u8[^{}]*\}'
        json_matches = re.findall(json_pattern, html_content, re.IGNORECASE)
        for json_match in json_matches:
            try:
                # Try to extract M3U8 URLs from JSON-like structures
                m3u8_in_json = re.findall(m3u8_pattern, json_match, re.IGNORECASE)
                for match in m3u8_in_json:
                    clean_url = re.sub(r'["\'\)\]\}]+$', '', match)
                    m3u8_urls.add(clean_url)
            except:
                continue
        
        return list(m3u8_urls)
    
    def scrape_m3u8_urls(self, url):
        """Main method to scrape M3U8 URLs from a given URL."""
        print(f"Scraping URL: {url}")
        
        html_content = self.fetch_html(url)
        if not html_content:
            return []
        
        m3u8_urls = self.find_m3u8_urls(html_content, url)
        
        if m3u8_urls:
            print(f"Found {len(m3u8_urls)} M3U8 URL(s):")
            for i, m3u8_url in enumerate(m3u8_urls, 1):
                print(f"{i}. {m3u8_url}")
        else:
            print("No M3U8 URLs found.")
        
        return m3u8_urls
    
    def copy_m3u8_url(self, url):
        """Scrape and copy the first M3U8 URL found to clipboard (if available)."""
        m3u8_urls = self.scrape_m3u8_urls(url)
        
        if m3u8_urls:
            first_url = m3u8_urls[0]
            try:
                import pyperclip
                pyperclip.copy(first_url)
                print(f"\nCopied to clipboard: {first_url}")
            except ImportError:
                print(f"\nFirst M3U8 URL: {first_url}")
                print("Note: Install 'pyperclip' package to enable clipboard copying.")
            
            return first_url
        
        return None

    def find_vlc_path(self):
        """Find VLC installation path on the system."""
        possible_paths = []
        
        system = platform.system().lower()
        
        if system == "windows":
            # Common VLC installation paths on Windows
            possible_paths = [
                r"C:\Program Files\VideoLAN\VLC\vlc.exe",
                r"C:\Program Files (x86)\VideoLAN\VLC\vlc.exe",
                r"C:\Users\{}\AppData\Local\Programs\VideoLAN\VLC\vlc.exe".format(os.getenv('USERNAME', '')),
            ]
        elif system == "darwin":  # macOS
            possible_paths = [
                "/Applications/VLC.app/Contents/MacOS/VLC",
                "/usr/local/bin/vlc",
            ]
        else:  # Linux and others
            possible_paths = [
                "/usr/bin/vlc",
                "/usr/local/bin/vlc",
                "/snap/bin/vlc",
                "/flatpak/exports/bin/org.videolan.VLC",
            ]
        
        # Check if VLC is in PATH
        try:
            subprocess.run(["vlc", "--version"], capture_output=True, check=True)
            return "vlc"
        except (subprocess.CalledProcessError, FileNotFoundError):
            pass
        
        # Check common installation paths
        for path in possible_paths:
            if os.path.isfile(path):
                return path
        
        return None

    def open_in_vlc(self, m3u8_url):
        """Open the M3U8 URL in VLC player."""
        vlc_path = self.find_vlc_path()
        
        if not vlc_path:
            return False, "VLC player not found. Please install VLC or ensure it's in your PATH."
        
        try:
            # Launch VLC with the M3U8 URL
            subprocess.Popen([vlc_path, m3u8_url], 
                           stdout=subprocess.DEVNULL, 
                           stderr=subprocess.DEVNULL)
            return True, f"Opened in VLC: {m3u8_url}"
        except Exception as e:
            return False, f"Failed to open VLC: {str(e)}"

    def gui_mode(self):
        """GUI mode with dialog boxes for URL input."""
        root = tk.Tk()
        root.withdraw()  # Hide the main window
        
        while True:
            # Ask for URL input
            url = simpledialog.askstring(
                "M3U8 Scraper", 
                "Enter URL to scrape for M3U8 files:\n(Click Cancel or leave empty to exit)",
                parent=root
            )
            
            if not url or url.strip() == "":
                break
            
            url = url.strip()
            
            try:
                # Show processing message
                processing_window = tk.Toplevel(root)
                processing_window.title("Processing...")
                processing_window.geometry("300x100")
                processing_window.resizable(False, False)
                
                # Center the window
                processing_window.transient(root)
                processing_window.grab_set()
                
                label = tk.Label(processing_window, text="Scraping URL for M3U8 files...\nPlease wait...", 
                               font=("Arial", 10))
                label.pack(expand=True)
                
                processing_window.update()
                
                # Scrape for M3U8 URLs
                m3u8_urls = self.scrape_m3u8_urls(url)
                
                processing_window.destroy()
                
                if m3u8_urls:
                    first_url = m3u8_urls[0]
                    
                    # Copy to clipboard
                    try:
                        import pyperclip
                        pyperclip.copy(first_url)
                        
                        # Ask if user wants to open in VLC
                        open_vlc = messagebox.askyesno(
                            "M3U8 Found!", 
                            f"Found {len(m3u8_urls)} M3U8 URL(s)!\n\nURL copied to clipboard:\n{first_url[:80]}{'...' if len(first_url) > 80 else ''}\n\nDo you want to open this stream in VLC player?",
                            parent=root
                        )
                        
                        if open_vlc:
                            success, message = self.open_in_vlc(first_url)
                            if success:
                                messagebox.showinfo("VLC Opened", message, parent=root)
                            else:
                                messagebox.showerror("VLC Error", message, parent=root)
                        else:
                            # Show success message without VLC
                            message = f"URL copied to clipboard!"
                            if len(m3u8_urls) > 1:
                                message += f"\n\n(Found {len(m3u8_urls)} total URLs - first one copied)"
                            messagebox.showinfo("Success!", message, parent=root)
                        
                    except ImportError:
                        messagebox.showwarning("Warning", 
                                             f"Found M3U8 URL but couldn't copy to clipboard:\n{first_url}\n\nInstall 'pyperclip' package to enable clipboard copying.", 
                                             parent=root)
                else:
                    messagebox.showwarning("No Results", "No M3U8 URLs found on this page.", parent=root)
                    
            except Exception as e:
                processing_window.destroy() if 'processing_window' in locals() else None
                messagebox.showerror("Error", f"An error occurred:\n{str(e)}", parent=root)
        
        root.destroy()

    def interactive_cli_mode(self):
        """Interactive command-line mode for continuous URL input."""
        print("M3U8 URL Scraper - Interactive Mode")
        print("===================================")
        print("Enter URLs to scrape for M3U8 files. Type 'quit', 'exit', or 'q' to stop.")
        print()
        
        while True:
            try:
                url = input("Enter URL (or 'quit' to exit): ").strip()
                
                if url.lower() in ['quit', 'exit', 'q', '']:
                    print("Goodbye!")
                    break
                
                print(f"\nScraping: {url}")
                print("-" * 50)
                
                # Scrape for M3U8 URLs
                m3u8_urls = self.scrape_m3u8_urls(url)
                
                if m3u8_urls:
                    first_url = m3u8_urls[0]
                    
                    # Copy to clipboard
                    try:
                        import pyperclip
                        pyperclip.copy(first_url)
                        print(f"✓ Copied to clipboard!")
                    except ImportError:
                        print("Note: Install 'pyperclip' package to enable clipboard copying.")
                    
                    # Ask about VLC
                    while True:
                        vlc_choice = input("\nOpen in VLC? (y/n/s to skip): ").strip().lower()
                        if vlc_choice in ['y', 'yes']:
                            success, message = self.open_in_vlc(first_url)
                            if success:
                                print(f"✓ {message}")
                            else:
                                print(f"✗ {message}")
                            break
                        elif vlc_choice in ['n', 'no', 's', 'skip']:
                            break
                        else:
                            print("Please enter 'y' for yes, 'n' for no, or 's' to skip.")
                else:
                    print("✗ No M3U8 URLs found on this page.")
                
                print("\n" + "="*60)
                
            except KeyboardInterrupt:
                print("\n\nGoodbye!")
                break
            except Exception as e:
                print(f"✗ Error: {e}")
                print("\n" + "="*60)


def main():
    parser = argparse.ArgumentParser(description='Scrape M3U8 URLs from web pages')
    parser.add_argument('url', nargs='?', help='URL to scrape for M3U8 files')
    parser.add_argument('--copy', '-c', action='store_true', 
                       help='Copy the first M3U8 URL found to clipboard')
    parser.add_argument('--all', '-a', action='store_true', 
                       help='Show all M3U8 URLs found (default behavior)')
    parser.add_argument('--gui', '-g', action='store_true',
                       help='Launch GUI mode with dialog boxes')
    parser.add_argument('--interactive', '-i', action='store_true',
                       help='Launch interactive command-line mode')
    parser.add_argument('--vlc', '-v', action='store_true',
                       help='Automatically open the first M3U8 URL in VLC player')
    parser.add_argument('--vlc-copy', action='store_true',
                       help='Copy to clipboard AND open in VLC player')
    
    args = parser.parse_args()
    
    scraper = M3U8Scraper()
    
    # If no URL provided and no specific mode flag, show GUI by default
    if not args.url and not args.gui and not args.interactive:
        scraper.gui_mode()
        return
    
    # If GUI flag is set, launch GUI mode
    if args.gui:
        scraper.gui_mode()
        return
    
    # If interactive flag is set, launch interactive CLI mode
    if args.interactive:
        scraper.interactive_cli_mode()
        return
    
    # Command line mode
    if args.vlc or args.vlc_copy:
        # Find M3U8 URLs
        m3u8_urls = scraper.scrape_m3u8_urls(args.url)
        if m3u8_urls:
            first_url = m3u8_urls[0]
            
            if args.vlc_copy:
                # Copy to clipboard first
                try:
                    import pyperclip
                    pyperclip.copy(first_url)
                    print(f"Copied to clipboard: {first_url}")
                except ImportError:
                    print("Note: Install 'pyperclip' package to enable clipboard copying.")
            
            # Open in VLC
            success, message = scraper.open_in_vlc(first_url)
            print(message)
            
            if not success:
                sys.exit(1)
        else:
            print("No M3U8 URLs found.")
            sys.exit(1)
    elif args.copy:
        result = scraper.copy_m3u8_url(args.url)
        if not result:
            sys.exit(1)
    else:
        results = scraper.scrape_m3u8_urls(args.url)
        if not results:
            sys.exit(1)


if __name__ == "__main__":
    # If run without command line arguments, launch GUI mode by default
    if len(sys.argv) == 1:
        scraper = M3U8Scraper()
        scraper.gui_mode()
    else:
        main()