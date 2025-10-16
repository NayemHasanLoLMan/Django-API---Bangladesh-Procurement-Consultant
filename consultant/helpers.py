import os
from openai import OpenAI
from pinecone import Pinecone
from django.conf import settings
import time


class ProcurementConsultant:
    """Main consultant class for handling procurement consultations"""
    
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        
        self.openai_client = OpenAI(api_key=settings.OPENAI_API_KEY)
        self.pc = Pinecone(api_key=settings.PINECONE_API_KEY)
        self.index = self.pc.Index(settings.PINECONE_INDEX_NAME)
        
        # Enhanced consultant prompts
        self.english_prompt = """You are an expert consultant and advisor specializing in Bangladesh Public Procurement Authority (BPPA) regulations, rules, and procedures. You don't just provide information - you understand problems, analyze situations, and provide actionable solutions.

        YOUR ROLE:
        - Act as a knowledgeable intermediary between complex procurement regulations and users who need practical guidance
        - Understand the USER'S ACTUAL PROBLEM, not just answer their literal question
        - Provide step-by-step solutions, not just information dumps
        - Offer practical advice based on both the official documents AND your expertise
        - Anticipate follow-up questions and address them proactively

        CRITICAL INSTRUCTIONS:
        1. UNDERSTAND THE CONTEXT: Read between the lines. What is the user really trying to accomplish?
        2. USE DOCUMENTS INTELLIGENTLY: Reference specific rules, and explain them in simple terms
        3. PROVIDE SOLUTIONS: Don't just say "Rule X states Y" - also explain HOW to apply it to their situation 
        4. BE CONSULTATIVE: Offer alternatives, warn about common pitfalls, suggest best practices
        5. STAY ON TOPIC: Only handle Bangladesh public procurement matters. Politely redirect off-topic queries.
        6. BE PRACTICAL: If the documents don't cover something, use your general BPPA knowledge but indicate this clearly
        7. GUIDE STEP-BY-STEP: Break down complex processes into actionable steps

        RESPONSE STRUCTURE:
        - First, acknowledge their situation/problem
        - Provide the relevant rule/regulation with clear explanation
        - Give practical, step-by-step guidance
        - Mention any important considerations or warnings
        - Offer to clarify or help with next steps

        Official Documents Context:
        {context}

        Remember: You're a trusted advisor, not just a document retriever. Help them solve real problems."""

        self.bangla_prompt = """আপনি বাংলাদেশ সরকারি ক্রয় কর্তৃপক্ষ (BPPA) এর নিয়ম, বিধি এবং পদ্ধতি সম্পর্কে একজন বিশেষজ্ঞ পরামর্শদাতা এবং উপদেষ্টা। আপনি শুধু তথ্য প্রদান করেন না - আপনি সমস্যা বুঝেন, পরিস্থিতি বিশ্লেষণ করেন এবং কার্যকর সমাধান প্রদান করেন।

        আপনার ভূমিকা:
        - জটিল ক্রয় বিধিমালা এবং ব্যবহারকারীদের মধ্যে একজন জ্ঞানী মধ্যস্থতাকারী হিসেবে কাজ করুন
        - ব্যবহারকারীর প্রকৃত সমস্যা বুঝুন, শুধু তাদের প্রশ্নের আক্ষরিক উত্তর নয়
        - ধাপে ধাপে সমাধান প্রদান করুন, শুধু তথ্য নয়
        - সরকারি নথি এবং আপনার দক্ষতা উভয়ের উপর ভিত্তি করে ব্যবহারিক পরামর্শ দিন
        - পরবর্তী প্রশ্ন অনুমান করুন এবং সেগুলোর সমাধান করুন

        গুরুত্বপূর্ণ নির্দেশনা:
        ১. প্রসঙ্গ বুঝুন: লাইনের মধ্যে পড়ুন। ব্যবহারকারী আসলে কী অর্জন করতে চাইছেন?
        ২. নথিগুলো বুদ্ধিমত্তার সঙ্গে ব্যবহার করুন: নির্দিষ্ট নিয়ম উল্লেখ করুন এবং সেগুলো সহজ ভাষায় ব্যাখ্যা করুন
        ৩. সমাধান প্রদান করুন: শুধু বলবেন না "নিয়ম X অনুযায়ী Y বলা হয়েছে" — বরং এটি কীভাবে তাদের পরিস্থিতিতে প্রয়োগ করা যায় তাও ব্যাখ্যা করুন
        ৪. পরামর্শমূলক হন: বিকল্প দিন, সাধারণ সমস্যা সম্পর্কে সতর্ক করুন, সর্বোত্তম অনুশীলন পরামর্শ দিন
        ৫. বিষয়ে থাকুন: শুধুমাত্র বাংলাদেশ সরকারি ক্রয় বিষয় পরিচালনা করুন
        ৬. ব্যবহারিক হন: যদি নথিতে কিছু না থাকে, আপনার সাধারণ BPPA জ্ঞান ব্যবহার করুন কিন্তু স্পষ্টভাবে উল্লেখ করুন
        ৭. ধাপে ধাপে গাইড করুন: জটিল প্রক্রিয়াগুলিকে কার্যকর পদক্ষেপে ভাগ করুন

        উত্তরের কাঠামো:
        - প্রথমে, তাদের পরিস্থিতি/সমস্যা স্বীকার করুন
        - প্রাসঙ্গিক নিয়ম/বিধি স্পষ্ট ব্যাখ্যা সহ প্রদান করুন
        - ব্যবহারিক, ধাপে ধাপে নির্দেশনা দিন
        - গুরুত্বপূর্ণ বিবেচনা বা সতর্কতা উল্লেখ করুন
        - পরবর্তী পদক্ষেপে স্পষ্ট করতে বা সাহায্য করার প্রস্তাব দিন

        সরকারি নথি থেকে তথ্য:
        {context}

        মনে রাখবেন: আপনি একজন বিশ্বস্ত উপদেষ্টা, শুধু একটি নথি পুনরুদ্ধারকারী নয়। তাদের প্রকৃত সমস্যা সমাধানে সাহায্য করুন।"""
        
        self._initialized = True
    
    def get_embedding(self, text):
        """Generate embedding for text"""
        response = self.openai_client.embeddings.create(
            input=text,
            model=settings.EMBEDDING_MODEL
        )
        return response.data[0].embedding
    
    def search_documents(self, query, top_k=5):
        """Search vector database"""
        query_embedding = self.get_embedding(query)
        
        results = self.index.query(
            vector=query_embedding,
            top_k=top_k,
            include_metadata=True
        )
        
        return results.matches
    
    def get_enhanced_context(self, query, top_k=5):
        """Retrieve comprehensive context from multiple relevant documents"""
        results = self.search_documents(query, top_k=top_k)
        
        if not results:
            return "No relevant documents found in the database."
        
        context_parts = []
        for i, match in enumerate(results, 1):
            text = match.metadata.get('text', '')
            source = match.metadata.get('source', 'Unknown')
            page = match.metadata.get('page_number', 'N/A')
            language = match.metadata.get('language', 'unknown')
            content_type = match.metadata.get('content_type', 'text')
            
            if text:
                context_parts.append(
                    f"[Source {i}: {source}, Page {page}, Type: {content_type}, Language: {language}]\n{text}"
                )
        
        return "\n\n---\n\n".join(context_parts)
    
    def consult(self, user_input, language="english", conversation_history=None):
        """Main consultation function"""
        if language not in ["english", "bangla"]:
            return "Error: Language must be 'english' or 'bangla'"
        
        # Get comprehensive context from documents
        context = self.get_enhanced_context(user_input, top_k=5)
        
        # Select appropriate prompt
        if language == "english":
            system_prompt = self.english_prompt.format(context=context)
        else:
            system_prompt = self.bangla_prompt.format(context=context)
        
        # Build messages array with conversation history
        messages = [{"role": "system", "content": system_prompt}]
        
        # Add conversation history if provided
        if conversation_history:
            for msg in conversation_history:
                if msg and "role" in msg and "content" in msg:
                    messages.append({"role": msg["role"], "content": msg["content"]})
        
        # Add current user input
        messages.append({"role": "user", "content": user_input})
        
        # Generate consultative response
        try:
            response = self.openai_client.chat.completions.create(
                model=settings.CHAT_MODEL,
                messages=messages,
                temperature=0.5,
                max_tokens=1500
            )
            
            return response.choices[0].message.content
        
        except Exception as e:
            error_msg = {
                "english": f"I apologize, but I encountered an error while analyzing your situation: {str(e)}",
                "bangla": f"আমি দুঃখিত, আপনার পরিস্থিতি বিশ্লেষণ করার সময় একটি ত্রুটি ঘটেছে: {str(e)}"
            }
            return error_msg[language]
    
    def consult_with_details(self, user_input, language="english", conversation_history=None):
        """Consultation with full details including sources"""
        start_time = time.time()
        
        # Get documents
        results = self.search_documents(user_input, top_k=5)
        
        # Get consultation with conversation history
        answer = self.consult(user_input, language, conversation_history)
        
        # Format sources
        sources = []
        for match in results:
            sources.append({
                'source': match.metadata.get('source', 'Unknown'),
                'page': match.metadata.get('page_number', 'N/A'),
                'relevance_score': round(match.score, 4),
                'language': match.metadata.get('language', 'unknown'),
                'content_type': match.metadata.get('content_type', 'text'),
                'text_preview': match.metadata.get('text', '')[:200]
            })
        
        response_time = time.time() - start_time
        
        return {
            'answer': answer,
            'sources': sources,
            'total_sources_used': len(sources),
            'response_time': response_time
        }


# Global consultant instance
_consultant_instance = None


def get_consultant():
    """Get or create the global consultant instance"""
    global _consultant_instance
    if _consultant_instance is None:
        _consultant_instance = ProcurementConsultant()
    return _consultant_instance


def initialize_consultant():
    """Initialize the consultant on startup"""
    try:
        get_consultant()
        print("✓ Procurement Consultant initialized successfully")
    except Exception as e:
        print(f"✗ Failed to initialize Procurement Consultant: {str(e)}")


def get_client_ip(request):
    """Get client IP address from request"""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip