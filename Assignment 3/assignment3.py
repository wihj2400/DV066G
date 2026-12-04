import os
import csv
from openai import OpenAI
import json

# Configuration
REPORTS_FOLDER = "."
SUMMARY_CSV_FILE = "classification_summary.csv"
API_KEY = os.getenv("OPENAI_API_KEY", "your-api-key-here")

# Initialize OpenAI client
client = OpenAI(api_key=API_KEY)

def classify_report(content):
    """Classify report content as bug, question, or new feature request"""

    # Prepare the prompt for the LLM
    system_prompt = """You are a document classifier. Analyze the following text and
    categorize it into one of these three categories:
    1. BUG - The user is reporting a technical issue or defect in software.
    2. QUESTION - The user is asking for help, clarification, or information.
    3. NEW FEATURE REQUEST - The user wants something new to be added to the product.
    
    Respond with ONLY the category name (bug/feature/question), nothing else."""

    response = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": content}
        ],
        temperature=0.1,
        max_tokens=10
    )

    classification = response.choices[0].message.content.strip().lower()

    # Map to our three categories
    category_map = {
        'bug': 'bug',
        'feature request': 'new feature',
        'feature': 'new feature',
        'question': 'question'
    }

    for key, value in category_map.items():
        if key in classification:
            return value

    # Default to question if unclear
    return 'question'

def get_reports_from_folder(folder_path):
    """Get all .txt files from the reports folder"""
    reports = []
    try:
        for filename in os.listdir(folder_path):
            if filename.lower().endswith('.txt'):
                file_path = os.path.join(folder_path, filename)
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                        reports.append({
                            'filename': filename,
                            'content': content
                        })
                except Exception as e:
                    print(f"Error reading {filename}: {e}")
    except FileNotFoundError:
        print(f"Folder not found: {folder_path}")
    return reports

def save_summary(reports, output_path):
    """Save classification results to CSV"""
    with open(output_path, 'w', newline='', encoding='utf-8') as csvfile:
        fieldnames = ['filename', 'classification']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

        writer.writeheader()
        for report in reports:
            # Re-run classification for each new content (in case content was added)
            classification = classify_report(report['content'])
            writer.writerow({
                'filename': report['filename'],
                'classification': classification
            })

def main():
    """Main function to process reports"""
    print("Getting reports from folder...")
    reports = get_reports_from_folder(REPORTS_FOLDER)

    if not reports:
        print("No requests found. Please add .txt files to the reports folder.")
        return

    print(f"Found {len(reports)} report(s). Processing...")

    for report in reports:
        filename = report['filename']
        print(f"\nClassifying {filename}...")

        classification = classify_report(report['content'])
        report['classification'] = classification

        print(f" Classification: {classification}")

    # Save to CSV
    summary_path = os.path.join(os.path.dirname(REPORTS_FOLDER), SUMMARY_CSV_FILE)
    save_summary(reports, summary_path)

    print(f"\nSummary saved to: {summary_path}")
    print("Classification complete!")

if __name__ == "__main__":
    main()