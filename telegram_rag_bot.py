#!/usr/bin/env python3
"""
Telegram RAG Bot - A simple Retrieval-Augmented Generation bot
Answers questions based on a knowledge base of documents.

Author: Generated for demonstration
"""

import os
import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes
from sentence_transformers import SentenceTransformer
import numpy as np

# Configure logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

def cosine_similarity(a, b):
    """Calculate cosine similarity between two vectors"""
    return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))

class SimpleRAG:
    """Simple RAG system using sentence transformers and cosine similarity"""

    def __init__(self):
        self.model = SentenceTransformer('all-MiniLM-L6-v2')
        self.documents = []
        self.knowledge_base = {
            "company_policies": """
# Company Policies

## Remote Work
Employees can work remotely up to 3 days per week with manager approval.

## Vacation
Employees get 2 weeks paid vacation annually. Requests need 2 weeks notice.

## Code of Conduct
Maintain professionalism, respect diversity, report harassment to HR.

## Data Security
Never share sensitive data externally. Use encrypted connections for remote work.
""",
            "tech_support": """
# Tech Support

## Password Reset
Go to login page → Forgot Password → Enter email → Check inbox → Set new password.

## VPN Access
Use OpenVPN with server: vpn.company.com and your AD credentials.

## Software Installation
Request via IT helpdesk with business justification.

## Email Issues
Check spam folder first. Clear browser cache if needed. Contact IT for account issues.
""",
            "office_info": """
# Office Information

## Hours
Monday-Friday: 9 AM - 6 PM
Saturday: 9 AM - 1 PM
Sunday: Closed

## Contact
Main Office: (555) 123-4567
HR: hr@company.com
IT Support: it@company.com

## Facilities
Employee gym available 6 AM - 8 PM weekdays. ID required for access.
""",
            "recipes": """
# Quick Recipes

## Chocolate Chip Cookies
Ingredients: 2¼ cups flour, 1 tsp baking soda, 1 cup butter, ¾ cup sugar, 1 egg, 2 cups chocolate chips
Instructions: Mix dry ingredients. Cream butter/sugar. Add egg. Combine. Fold in chips. Bake at 375°F for 9-11 minutes.

## Spaghetti Carbonara
Ingredients: 200g spaghetti, 100g pancetta, 2 eggs, 50g parmesan, black pepper
Instructions: Cook pasta. Fry pancetta. Whisk eggs with cheese. Combine hot pasta with egg mixture. Add pancetta and pepper.
"""
        }

    def load_documents(self):
        """Load and embed all knowledge base documents"""
        self.documents = []

        for doc_name, content in self.knowledge_base.items():
            # Split into paragraphs
            paragraphs = [p.strip() for p in content.split('\n\n') if p.strip() and len(p) > 20]

            for para in paragraphs:
                embedding = self.model.encode(para)
                self.documents.append({
                    'content': para,
                    'source': doc_name,
                    'embedding': embedding
                })

        print(f"Loaded {len(self.documents)} document chunks")

    def search(self, query, top_k=3):
        """Find most relevant documents for a query"""
        if not self.documents:
            self.load_documents()

        query_embedding = self.model.encode(query)
        similarities = []

        for doc in self.documents:
            sim = cosine_similarity(query_embedding, doc['embedding'])
            similarities.append(sim)

        similarities = np.array(similarities)
        top_indices = np.argsort(similarities)[::-1][:top_k]

        results = []
        for idx in top_indices:
            doc = self.documents[idx]
            results.append({
                'content': doc['content'],
                'source': doc['source'],
                'similarity': similarities[idx]
            })

        return results

    def answer_question(self, question):
        """Generate an answer for a question using retrieved documents"""
        results = self.search(question)

        if not results:
            return "I couldn't find relevant information for your question."

        # Get the most relevant result
        best_match = results[0]

        # Simple answer generation - just return the relevant content
        source_name = best_match['source'].replace('_', ' ').title()

        answer = f"From {source_name}:\n\n{best_match['content']}"

        # If we have other relevant results, mention them briefly
        if len(results) > 1 and results[1]['similarity'] > 0.3:
            answer += f"\n\nRelated: {results[1]['content'][:100]}..."

        return answer

# Initialize RAG system
rag = SimpleRAG()

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /start command"""
    welcome_msg = """
🤖 Hi! I'm your RAG assistant bot.

I can answer questions about:
• Company policies
• Tech support
• Office information
• Simple recipes

Use /help to see commands!
"""
    await update.message.reply_text(welcome_msg)

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /help command"""
    help_text = """
📋 Available Commands:

/start - Welcome message
/help - Show this help
/ask <question> - Ask me anything!
/image - Image description (coming soon)

Examples:
/ask What is the vacation policy?
/ask How do I reset my password?
/ask What are office hours?
/ask How to make cookies?
"""
    await update.message.reply_text(help_text)

async def ask_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /ask command"""
    if not context.args:
        await update.message.reply_text("Please ask a question! Example: /ask What is the vacation policy?")
        return

    question = ' '.join(context.args)
    await update.message.reply_text(f"🔍 Searching for: {question}...")

    try:
        answer = rag.answer_question(question)

        # Keep response under Telegram's 4096 character limit
        if len(answer) > 4000:
            answer = answer[:4000] + "..."

        await update.message.reply_text(answer)

    except Exception as e:
        logger.error(f"Error answering question: {e}")
        await update.message.reply_text("Sorry, I encountered an error. Please try again.")

async def image_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /image command"""
    await update.message.reply_text("📷 Image description feature coming soon! Use /ask for text questions.")

def main():
    """Main function to run the bot"""
    # Get bot token from environment
    token = os.getenv('TELEGRAM_BOT_TOKEN')

    if not token:
        print("❌ Error: TELEGRAM_BOT_TOKEN environment variable not set!")
        print("\nTo get a bot token:")
        print("1. Message @BotFather on Telegram")
        print("2. Send /newbot and follow instructions")
        print("3. Copy the token and set it as an environment variable")
        print("\nExample:")
        print("Windows: set TELEGRAM_BOT_TOKEN=your_token_here")
        print("Linux/Mac: export TELEGRAM_BOT_TOKEN=your_token_here")
        return

    # Load documents
    print("📚 Loading knowledge base...")
    rag.load_documents()

    # Create and configure bot
    application = Application.builder().token(token).build()

    # Add command handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("ask", ask_command))
    application.add_handler(CommandHandler("image", image_command))

    # Start the bot
    print("✅ Bot is running! Press Ctrl+C to stop.")
    print("💡 Send /start to your bot on Telegram to begin!")

    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    main()