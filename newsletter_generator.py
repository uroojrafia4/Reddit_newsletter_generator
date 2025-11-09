"""
Reddit Newsletter Generator
A tool to create beautiful HTML newsletters from Reddit posts
"""
import logging
import os
import sys

if getattr(sys, 'frozen', False):
    # Running as compiled .exe
    log_path = os.path.join(os.path.dirname(sys.executable), 'debug.log')
else:
    # Running as script
    log_path = 'debug.log'

logging.basicConfig(
    filename=log_path,
    level=logging.DEBUG,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

logging.info("Application started")

import praw
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from datetime import datetime
import webbrowser
import json

class NewsletterGenerator:
    def __init__(self, root):
        self.root = root
        self.root.title("Reddit Newsletter Generator")
        self.root.geometry("700x750")
        self.root.resizable(False, False)
        
        # Set modern colors
        self.bg_color = "#f5f7fa"
        self.primary_color = "#667eea"
        self.secondary_color = "#764ba2"
        
        self.root.configure(bg=self.bg_color)
        
        # Credentials file path
        if getattr(sys, 'frozen', False):
            # Running as compiled .exe
            self.creds_file = os.path.join(os.path.dirname(sys.executable), '.reddit_creds.json')
        else:
            # Running as script
            self.creds_file = '.reddit_creds.json'
        
        self.create_ui()
        self.load_credentials()
        
    def load_credentials(self):
        """Load saved credentials if they exist"""
        try:
            if os.path.exists(self.creds_file):
                with open(self.creds_file, 'r') as f:
                    creds = json.load(f)
                    self.client_id_entry.insert(0, creds.get('client_id', ''))
                    self.client_secret_entry.insert(0, creds.get('client_secret', ''))
                logging.info("Credentials loaded successfully")
        except Exception as e:
            logging.error(f"Error loading credentials: {e}")
    
    def save_credentials(self, client_id, client_secret):
        """Save credentials to file"""
        try:
            creds = {
                'client_id': client_id,
                'client_secret': client_secret
            }
            with open(self.creds_file, 'w') as f:
                json.dump(creds, f)
            logging.info("Credentials saved successfully")
        except Exception as e:
            logging.error(f"Error saving credentials: {e}")
    
    def clear_credentials(self):
        """Clear saved credentials - FOR DEVELOPER USE BEFORE DELIVERY"""
        try:
            if os.path.exists(self.creds_file):
                os.remove(self.creds_file)
                self.client_id_entry.delete(0, tk.END)
                self.client_secret_entry.delete(0, tk.END)
                messagebox.showinfo("Cleared", "Credentials cleared successfully!")
                logging.info("Credentials cleared")
        except Exception as e:
            logging.error(f"Error clearing credentials: {e}")
            messagebox.showerror("Error", f"Could not clear credentials: {e}")
        
    def create_ui(self):
        # Header
        header_frame = tk.Frame(self.root, bg=self.primary_color, height=120)
        header_frame.pack(fill="x")
        header_frame.pack_propagate(False)
        
        title_label = tk.Label(
            header_frame,
            text="✨ Reddit Newsletter Generator",
            font=("Arial", 24, "bold"),
            bg=self.primary_color,
            fg="white"
        )
        title_label.pack(pady=25)
        
        subtitle = tk.Label(
            header_frame,
            text="Create beautiful newsletters in 30 seconds",
            font=("Arial", 11),
            bg=self.primary_color,
            fg="white"
        )
        subtitle.pack()
        
        # Main content frame
        content_frame = tk.Frame(self.root, bg=self.bg_color)
        content_frame.pack(fill="both", expand=True, padx=30, pady=30)
        
        # Reddit API Credentials Section
        cred_frame = tk.Frame(content_frame, bg=self.bg_color)
        cred_frame.pack(fill="x")
        
        cred_label = tk.Label(
            cred_frame,
            text="📋 Reddit API Credentials (One-Time Setup)",
            font=("Arial", 12, "bold"),
            bg=self.bg_color,
            fg="#2d3748"
        )
        cred_label.pack(side="left", anchor="w", pady=(0, 10))
        
        # Clear button (for developer use)
        clear_btn = tk.Button(
            cred_frame,
            text="🗑️ Clear",
            font=("Arial", 8),
            bg="#f56565",
            fg="white",
            cursor="hand2",
            relief="flat",
            command=self.clear_credentials,
            padx=10,
            pady=2
        )
        clear_btn.pack(side="right", pady=(0, 10))
        
        # Client ID
        tk.Label(content_frame, text="Client ID:", font=("Arial", 10), 
                bg=self.bg_color, fg="#4a5568").pack(anchor="w")
        self.client_id_entry = tk.Entry(content_frame, font=("Arial", 10), width=60)
        self.client_id_entry.pack(pady=(0, 10), ipady=5)
        
        # Client Secret
        tk.Label(content_frame, text="Client Secret:", font=("Arial", 10),
                bg=self.bg_color, fg="#4a5568").pack(anchor="w")
        self.client_secret_entry = tk.Entry(content_frame, font=("Arial", 10), width=60, show="*")
        self.client_secret_entry.pack(pady=(0, 15), ipady=5)
        
        # Separator
        separator = tk.Frame(content_frame, height=2, bg="#e2e8f0")
        separator.pack(fill="x", pady=15)
        
        # Newsletter Settings Section
        settings_label = tk.Label(
            content_frame,
            text="⚙️ Newsletter Settings",
            font=("Arial", 12, "bold"),
            bg=self.bg_color,
            fg="#2d3748"
        )
        settings_label.pack(anchor="w", pady=(0, 10))
        
        # Subreddits
        tk.Label(content_frame, text="Subreddits (comma-separated):", 
                font=("Arial", 10), bg=self.bg_color, fg="#4a5568").pack(anchor="w")
        self.subreddits_entry = tk.Entry(content_frame, font=("Arial", 10), width=60)
        self.subreddits_entry.insert(0, "technology,startups,entrepreneur")
        self.subreddits_entry.pack(pady=(0, 5), ipady=5)
        
        tk.Label(content_frame, text="Example: technology,AI,machinelearning",
                font=("Arial", 8), bg=self.bg_color, fg="#718096").pack(anchor="w", pady=(0, 10))
        
        # Posts per subreddit
        tk.Label(content_frame, text="Posts per Subreddit:", 
                font=("Arial", 10), bg=self.bg_color, fg="#4a5568").pack(anchor="w")
        self.posts_var = tk.StringVar(value="10")
        posts_dropdown = ttk.Combobox(content_frame, textvariable=self.posts_var,
                                     values=["5", "10", "15", "20"],
                                     state="readonly", font=("Arial", 10), width=57)
        posts_dropdown.pack(pady=(0, 10), ipady=3)
        
        # Time period
        tk.Label(content_frame, text="Time Period:", 
                font=("Arial", 10), bg=self.bg_color, fg="#4a5568").pack(anchor="w")
        self.period_var = tk.StringVar(value="week")
        period_dropdown = ttk.Combobox(content_frame, textvariable=self.period_var,
                                      values=["day", "week", "month", "year"],
                                      state="readonly", font=("Arial", 10), width=57)
        period_dropdown.pack(pady=(0, 10), ipady=3)
        
        # Newsletter title
        tk.Label(content_frame, text="Newsletter Title (optional):", 
                font=("Arial", 10), bg=self.bg_color, fg="#4a5568").pack(anchor="w")
        self.title_entry = tk.Entry(content_frame, font=("Arial", 10), width=60)
        self.title_entry.pack(pady=(0, 20), ipady=5)
        
        # Generate button
        self.generate_btn = tk.Button(
            content_frame,
            text="📧 Generate Newsletter",
            font=("Arial", 12, "bold"),
            bg=self.primary_color,
            fg="white",
            activebackground=self.secondary_color,
            activeforeground="white",
            cursor="hand2",
            relief="flat",
            command=self.generate_newsletter,
            height=2
        )
        self.generate_btn.pack(fill="x", pady=(0, 10))
        
        # Status label
        self.status_label = tk.Label(
            content_frame,
            text="",
            font=("Arial", 9),
            bg=self.bg_color,
            fg="#718096",
            wraplength=600,
            justify="left"
        )
        self.status_label.pack(anchor="w")
        
    def generate_newsletter(self):
        # Get values
        client_id = self.client_id_entry.get().strip()
        client_secret = self.client_secret_entry.get().strip()
        subreddits_text = self.subreddits_entry.get().strip()
        posts_count = int(self.posts_var.get())
        time_period = self.period_var.get()
        newsletter_title = self.title_entry.get().strip()
        
        # Validation
        if not client_id or not client_secret:
            messagebox.showerror("Error", "Please enter your Reddit API credentials.\n\nSee README.md for instructions on how to get them.")
            return
            
        if not subreddits_text:
            messagebox.showerror("Error", "Please enter at least one subreddit.")
            return
        
        # Parse subreddits
        subreddits = [s.strip() for s in subreddits_text.split(",") if s.strip()]
        
        if not subreddits:
            messagebox.showerror("Error", "Please enter valid subreddit names.")
            return
        
        # Save credentials for next time
        self.save_credentials(client_id, client_secret)
        
        # Disable button and show status
        self.generate_btn.config(state="disabled", text="⏳ Generating...")
        self.status_label.config(text="Connecting to Reddit...", fg="#667eea")
        self.root.update()
        
        try:
            # Initialize Reddit API
            reddit = praw.Reddit(
                client_id=client_id,
                client_secret=client_secret,
                user_agent="newsletter_generator_v1.0"
            )
            
            # Collect posts
            all_posts = []
            for sub_name in subreddits:
                self.status_label.config(text=f"Fetching posts from r/{sub_name}...")
                self.root.update()
                
                try:
                    subreddit = reddit.subreddit(sub_name)
                    
                    # Get top posts based on time period
                    if time_period == "day":
                        posts = subreddit.top("day", limit=posts_count)
                    elif time_period == "week":
                        posts = subreddit.top("week", limit=posts_count)
                    elif time_period == "month":
                        posts = subreddit.top("month", limit=posts_count)
                    else:
                        posts = subreddit.top("year", limit=posts_count)
                    
                    for post in posts:
                        all_posts.append({
                            'title': post.title,
                            'score': post.score,
                            'url': f"https://reddit.com{post.permalink}",
                            'summary': post.selftext[:300] if post.selftext else "Click to read the full discussion on Reddit.",
                            'subreddit': sub_name
                        })
                        
                except Exception as e:
                    messagebox.showwarning("Warning", f"Could not fetch from r/{sub_name}: {str(e)}")
                    continue
            
            if not all_posts:
                messagebox.showerror("Error", "No posts were fetched. Please check your subreddit names and try again.")
                self.generate_btn.config(state="normal", text="📧 Generate Newsletter")
                self.status_label.config(text="", fg="#718096")
                return
            
            # Sort by score
            all_posts.sort(key=lambda x: x['score'], reverse=True)
            
            # Generate HTML
            self.status_label.config(text="Creating beautiful HTML newsletter...")
            self.root.update()
            
            title = newsletter_title or f"Your {' & '.join(subreddits)} Weekly Digest"
            html = self.generate_html(title, all_posts, subreddits)
            
            # Save HTML file
            filename = "newsletter.html"
            with open(filename, "w", encoding="utf-8") as f:
                f.write(html)
            
            # Open in browser
            webbrowser.open(f"file://{os.path.abspath(filename)}")
            
            # Success
            self.status_label.config(
                text=f"✅ Success! Newsletter saved as '{filename}' and opened in your browser.\nCopy-paste the content into Substack, Mailchimp, or any email platform!",
                fg="#48bb78"
            )
            messagebox.showinfo(
                "Success!",
                f"Newsletter generated successfully!\n\n"
                f"Total posts: {len(all_posts)}\n"
                f"Subreddits: {', '.join(subreddits)}\n\n"
                f"The newsletter has been saved as '{filename}' and opened in your browser.\n\n"
                f"Copy-paste it into your email platform!"
            )
            
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred:\n\n{str(e)}\n\nPlease check your credentials and try again.")
            self.status_label.config(text="❌ Generation failed. Please check the error message.", fg="#f56565")
        
        finally:
            self.generate_btn.config(state="normal", text="📧 Generate Newsletter")
    
    def generate_html(self, title, posts, subreddits):
        """Generate beautiful HTML newsletter"""
        
        posts_html = ""
        for i, post in enumerate(posts):
            posts_html += f"""
                <div class="post">
                    <div class="post-header">
                        <div class="upvotes">↑ {post['score']:,}</div>
                        <span class="subreddit-badge">r/{post['subreddit']}</span>
                    </div>
                    <h2>{post['title']}</h2>
                    <p>{post['summary']}</p>
                    <a href="{post['url']}" class="read-more">Read Full Discussion →</a>
                </div>
                {"<div class='divider'></div>" if i < len(posts) - 1 else ""}
            """
        
        subreddit_tags = "".join([f"<span class='tag'>r/{s}</span>" for s in subreddits])
        
        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 40px 20px;
            line-height: 1.6;
        }}
        .container {{
            max-width: 680px;
            margin: 0 auto;
            background: white;
            border-radius: 16px;
            overflow: hidden;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
        }}
        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 50px 40px;
            text-align: center;
            color: white;
        }}
        .header h1 {{
            font-size: 32px;
            font-weight: 700;
            margin-bottom: 12px;
            text-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        .header p {{
            font-size: 16px;
            opacity: 0.95;
            font-weight: 500;
        }}
        .subreddit-tags {{
            display: flex;
            justify-content: center;
            flex-wrap: wrap;
            gap: 8px;
            margin-top: 20px;
        }}
        .tag {{
            background: rgba(255,255,255,0.2);
            backdrop-filter: blur(10px);
            padding: 6px 16px;
            border-radius: 20px;
            font-size: 13px;
            font-weight: 600;
            border: 1px solid rgba(255,255,255,0.3);
        }}
        .content {{
            padding: 50px 40px;
        }}
        .post {{
            margin-bottom: 40px;
            padding: 30px;
            background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
            border-radius: 12px;
            border-left: 5px solid #667eea;
            transition: transform 0.3s ease, box-shadow 0.3s ease;
        }}
        .post:hover {{
            transform: translateX(5px);
            box-shadow: 0 10px 30px rgba(102, 126, 234, 0.2);
        }}
        .post-header {{
            display: flex;
            align-items: center;
            gap: 12px;
            margin-bottom: 12px;
        }}
        .upvotes {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 8px 14px;
            border-radius: 8px;
            font-weight: 700;
            font-size: 14px;
            min-width: 60px;
            text-align: center;
            box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
        }}
        .subreddit-badge {{
            background: rgba(102, 126, 234, 0.1);
            color: #667eea;
            padding: 4px 12px;
            border-radius: 6px;
            font-size: 12px;
            font-weight: 600;
        }}
        .post h2 {{
            font-size: 22px;
            color: #2d3748;
            margin-bottom: 14px;
            font-weight: 700;
            line-height: 1.4;
        }}
        .post p {{
            color: #4a5568;
            font-size: 16px;
            margin-bottom: 18px;
            line-height: 1.7;
        }}
        .read-more {{
            display: inline-block;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 12px 28px;
            text-decoration: none;
            border-radius: 8px;
            font-weight: 600;
            font-size: 14px;
            transition: all 0.3s ease;
            box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
        }}
        .read-more:hover {{
            transform: translateY(-2px);
            box-shadow: 0 6px 20px rgba(102, 126, 234, 0.4);
        }}
        .footer {{
            background: #f7fafc;
            padding: 40px;
            text-align: center;
            border-top: 3px solid #667eea;
        }}
        .footer p {{
            color: #718096;
            font-size: 14px;
            margin-bottom: 8px;
        }}
        .footer a {{
            color: #667eea;
            text-decoration: none;
            font-weight: 600;
        }}
        .divider {{
            height: 2px;
            background: linear-gradient(90deg, transparent, #667eea, transparent);
            margin: 30px 0;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>✨ {title}</h1>
            <p>{datetime.now().strftime('%A, %B %d, %Y')}</p>
            <div class="subreddit-tags">
                {subreddit_tags}
            </div>
        </div>
        
        <div class="content">
            {posts_html}
        </div>
        
        <div class="footer">
            <p><strong>Curated from Reddit's finest communities</strong></p>
            <p style="margin-top: 20px; font-size: 12px;">
                <a href="#">Unsubscribe</a> | <a href="#">Update Preferences</a>
            </p>
        </div>
    </div>
</body>
</html>"""
        
        return html

if __name__ == "__main__":
    root = tk.Tk()
    app = NewsletterGenerator(root)
    root.mainloop()