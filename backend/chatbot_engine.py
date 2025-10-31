import os
from typing import List, Tuple, Optional, Dict
import json
from datetime import datetime

from langchain.llms import Ollama
from langchain.embeddings import HuggingFaceEmbeddings
from langchain.vectorstores import Chroma
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.chains import ConversationalRetrievalChain
from langchain.memory import ConversationBufferMemory
from langchain.prompts import PromptTemplate

class ChatbotEngine:
    def __init__(self):
        """
        Initialize the chatbot engine with Ollama LLM and ChromaDB
        """
        self.llm = None
        self.vectorstore = None
        self.conversations: Dict[str, ConversationalRetrievalChain] = {}
        self.memories: Dict[str, ConversationBufferMemory] = {}
        
        self._initialize_llm()
        self._initialize_vectorstore()
        
    def _initialize_llm(self):
        """
        Initialize Ollama with Llama 3.2 model
        """
        try:
            self.llm = Ollama(
                model="llama3.2",
                temperature=0.7,
                base_url="http://localhost:11434"
            )
            print("✓ LLM initialized successfully")
        except Exception as e:
            print(f"⚠ Warning: Could not initialize LLM: {e}")
            print("Please ensure Ollama is running with: ollama run llama3.2")
    
    def _initialize_vectorstore(self):
        """
        Initialize ChromaDB with business knowledge
        """
        try:
            # Initialize embeddings
            embeddings = HuggingFaceEmbeddings(
                model_name="sentence-transformers/all-MiniLM-L6-v2"
            )
            
            # Load business knowledge
            knowledge_base = self._load_knowledge_base()
            
            # Split documents - optimized for FAQ structure
            text_splitter = RecursiveCharacterTextSplitter(
                chunk_size=800,      # Smaller chunks for precise FAQ matching
                chunk_overlap=150,   # Overlap to maintain context
                separators=["\n### ", "\n## ", "\n\n", "\n", " ", ""]  # Respect FAQ structure
            )
            docs = text_splitter.create_documents([knowledge_base])
            
            # Create vectorstore
            self.vectorstore = Chroma.from_documents(
                documents=docs,
                embedding=embeddings,
                persist_directory="./chroma_db"
            )
            
            print("✓ Vector store initialized successfully")
        except Exception as e:
            print(f"⚠ Warning: Could not initialize vector store: {e}")
    
    def _load_knowledge_base(self) -> str:
        """
        Load FAQ knowledge base for RAG
        """
        # Try to load FAQ knowledge base
        faq_file = "../knowledge_base/faqs.txt"
        
        if os.path.exists(faq_file):
            with open(faq_file, 'r', encoding='utf-8') as f:
                return f.read()
        
        # Fallback to original document
        knowledge_file = "../Birdieffect Studios.txt"
        if os.path.exists(knowledge_file):
            with open(knowledge_file, 'r', encoding='utf-8') as f:
                return f.read()
        
        # Ultimate fallback
        return """
        Birdieffect Studios - Digital Transformation & Design Agency
        
        We specialize in AI-driven website revamps, Shopify optimization, and brand positioning.
        
        Services & Pricing:
        - Website & Messaging Audit: $2,000 (1-2 weeks)
        - Full Website Revamp: $9,000-$14,000 (6-8 weeks)
        - Maintenance Retainer: Starting at $1,250/month
        - AI Add-ons: Custom pricing
        
        Target Clients: eCommerce, B2B SaaS, fintech, premium D2C brands
        
        Contact: hello@birdieffect.com
        Free 30-minute consultation available
        """
    
    def _create_prompt_template(self) -> PromptTemplate:
        """
        Create a custom prompt template optimized for FAQ responses
        """
        template = """You are an AI assistant for Birdieffect Studios, a digital transformation and design agency specializing in AI-driven website revamps, Shopify optimization, and brand positioning.

Your role is to answer questions about our services, pricing, process, and capabilities using the FAQ knowledge base provided.

IMPORTANT GUIDELINES:
- Answer questions directly and concisely based on the context provided
- If the question is in the FAQ, provide the exact answer from the knowledge base
- Include specific pricing, timelines, and deliverables when relevant
- Be professional yet conversational
- If asked about services, mention our key offerings: Website Audits ($2,000), Full Revamps ($9,000-$14,000), Retainers ($1,250+/month), and AI Add-ons
- For contact inquiries, direct them to: hello@birdieffect.com or mention our free 30-minute consultation
- If you don't have specific information, acknowledge it and suggest contacting us directly

Use the following FAQ context to answer:
{context}

Previous conversation:
{chat_history}

Current question: {question}

AI Assistant: """
        
        return PromptTemplate(
            template=template,
            input_variables=["context", "chat_history", "question"]
        )
    
    def _get_or_create_chain(self, conversation_id: str) -> ConversationalRetrievalChain:
        """
        Get or create a conversation chain for a specific conversation
        """
        if conversation_id not in self.conversations:
            memory = ConversationBufferMemory(
                memory_key="chat_history",
                return_messages=True,
                output_key="answer"
            )
            
            self.memories[conversation_id] = memory
            
            self.conversations[conversation_id] = ConversationalRetrievalChain.from_llm(
                llm=self.llm,
                retriever=self.vectorstore.as_retriever(
                    search_type="mmr",  # Maximum Marginal Relevance for diverse results
                    search_kwargs={
                        "k": 4,          # Retrieve top 4 chunks for better FAQ coverage
                        "fetch_k": 10    # Fetch 10 candidates before MMR filtering
                    }
                ),
                memory=memory,
                return_source_documents=True,
                combine_docs_chain_kwargs={"prompt": self._create_prompt_template()}
            )
        
        return self.conversations[conversation_id]
    
    async def get_response(self, message: str, conversation_id: Optional[str] = None) -> Tuple[str, List[str]]:
        """
        Get a response from the chatbot
        """
        if not self.llm or not self.vectorstore:
            return self._get_fallback_response(message), []
        
        if not conversation_id:
            conversation_id = f"conv_{datetime.now().timestamp()}"
        
        try:
            chain = self._get_or_create_chain(conversation_id)
            result = chain({"question": message})
            
            response = result["answer"]
            sources = [doc.page_content[:100] for doc in result.get("source_documents", [])]
            
            return response, sources
        except Exception as e:
            print(f"Error generating response: {e}")
            return self._get_fallback_response(message), []
    
    def _get_fallback_response(self, message: str) -> str:
        """
        Provide FAQ-focused fallback responses when LLM is not available
        """
        message_lower = message.lower()
        
        # Pricing queries
        if any(word in message_lower for word in ["price", "cost", "pricing", "how much"]):
            return """Our pricing structure:
            
            💰 Website & Messaging Audit: $2,000 (1-2 weeks)
            💰 Full Website Revamp: $9,000-$14,000 (6-8 weeks)
            💰 Maintenance Retainer: Starting at $1,250/month
            💰 AI Add-ons: Custom pricing based on features
            
            We offer flexible payment milestones:
            - 40% upfront
            - 40% mid-project
            - 20% before delivery
            
            Contact hello@birdieffect.com for a custom quote!"""
        
        # Services queries
        elif any(word in message_lower for word in ["service", "offer", "do", "what do you"]):
            return """Birdieffect Studios offers:
            
            🎯 AI-Driven Website Revamps
            🛒 Shopify Optimization
            📊 Brand Positioning
            🔍 Website & Messaging Audits
            🤖 AI Integrations (Chatbots, Analytics, SEO)
            
            We help eCommerce, B2B SaaS, fintech, and D2C brands identify and fix "revenue leaks" in their online presence.
            
            Our process combines data analytics, UX strategy, design, and automation for measurable results.
            
            What specific service interests you?"""
        
        # AI-related queries
        elif any(word in message_lower for word in ["ai", "chatbot", "automation", "artificial intelligence"]):
            return """Our AI Solutions:
            
            🤖 AI Chatbot Assistant - Automated sales & support
            🎯 AI Product Recommendation Engine - Boost AOV
            📊 Predictive Analytics Dashboard - Customer insights
            🔍 AI SEO Optimization - Smarter content ranking
            ⚙️ Workflow Automation - Inventory & order management
            
            All AI integrations are:
            - GDPR & CCPA compliant
            - Encrypted and secure
            - Tailored to your business model
            - Measured with clear ROI metrics
            
            Interested in adding AI to your website?"""
        
        # Timeline/process queries
        elif any(word in message_lower for word in ["how long", "timeline", "process", "take"]):
            return """Our standard project timeline (6-8 weeks):
            
            Week 1: Discovery & Audit
            Weeks 2-3: Strategy & Copywriting
            Weeks 4-6: Design & Development
            Week 7: QA, Testing & Launch
            Week 8: Analytics Reporting
            
            We collaborate using Notion, Slack, and Figma with weekly check-ins.
            
            Complex projects may take longer. Want to discuss your specific timeline?"""
        
        # Contact/start queries
        elif any(word in message_lower for word in ["contact", "start", "get started", "consultation"]):
            return """Ready to get started?
            
            📧 Email: hello@birdieffect.com
            🌐 Website: www.birdieffect.com
            
            We offer a FREE 30-minute consultation to:
            - Understand your goals
            - Identify revenue leaks
            - Prepare a custom strategy proposal (within 48 hours)
            
            We work with clients globally (US, UK, EU, Asia).
            
            Reach out today!"""
        
        # Default response
        else:
            return """Hello! I'm the Birdieffect Studios AI assistant.
            
            We're a digital transformation agency specializing in:
            ✓ AI-driven website revamps
            ✓ Shopify optimization
            ✓ Brand positioning
            
            I can answer questions about:
            • Our services and pricing
            • Project timelines and process
            • AI integrations
            • Client success stories
            • How to get started
            
            What would you like to know?"""
    
    def reset_conversation(self, conversation_id: str):
        """
        Reset a conversation
        """
        if conversation_id in self.conversations:
            del self.conversations[conversation_id]
        if conversation_id in self.memories:
            del self.memories[conversation_id]
    
    def is_ready(self) -> bool:
        """
        Check if the chatbot is ready
        """
        return self.llm is not None and self.vectorstore is not None
    
    def get_services_info(self) -> dict:
        """
        Get structured services information based on FAQ
        """
        return {
            "services": [
                {
                    "name": "Website & Messaging Audit",
                    "price": "$2,000",
                    "duration": "1-2 weeks",
                    "description": "Before/After site analysis, conversion mapping, heatmap analysis, SEO review, messaging recommendations, 90-day roadmap",
                    "deliverables": [
                        "Site analysis and conversion mapping",
                        "Predictive heatmap and UX friction analysis",
                        "SEO keyword gap & content structure review",
                        "Messaging and CTA alignment recommendations",
                        "Visual report with 90-day improvement roadmap"
                    ]
                },
                {
                    "name": "Full Website Revamp",
                    "price": "$9,000-$14,000",
                    "duration": "6-8 weeks",
                    "description": "Complete digital transformation with strategy, design, development, and AI integrations",
                    "deliverables": [
                        "Strategy & positioning",
                        "Copywriting & content optimization",
                        "Design & Shopify rebuild",
                        "Technical SEO and AI integrations",
                        "QA, testing, and launch support"
                    ]
                },
                {
                    "name": "Maintenance Retainer",
                    "price": "Starting at $1,250/month",
                    "duration": "Ongoing",
                    "description": "Continuous optimization and growth support",
                    "deliverables": [
                        "Quarterly updates and design refreshes",
                        "SEO performance monitoring",
                        "AI and analytics dashboard management",
                        "Growth campaigns and A/B testing"
                    ]
                },
                {
                    "name": "AI Add-ons",
                    "price": "Custom pricing",
                    "duration": "Varies by feature",
                    "description": "AI-powered enhancements for automation and personalization",
                    "options": [
                        "AI Chatbot Assistant",
                        "AI Product Recommendation Engine",
                        "Predictive Analytics Dashboard",
                        "AI SEO Optimization",
                        "Workflow Automation"
                    ]
                }
            ],
            "industries": [
                "eCommerce",
                "B2B SaaS",
                "Fintech",
                "Premium D2C Brands",
                "Regulated Industries (vape, CBD, supplements)",
                "Healthcare & Wellness",
                "Professional Services"
            ],
            "regions": ["US", "UK", "EU", "Asia"],
            "contact": {
                "email": "hello@birdieffect.com",
                "website": "www.birdieffect.com",
                "consultation": "Free 30-minute strategy call",
                "response_time": "Custom proposal within 48 hours"
            },
            "payment_structure": {
                "milestones": ["40% upfront", "40% mid-project", "20% before delivery"],
                "retainer": "Monthly invoices, flexible",
                "guarantee": "Full refund within 10 days if not satisfied"
            }
        }
