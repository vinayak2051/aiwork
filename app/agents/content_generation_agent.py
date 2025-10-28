"""Content Generation Agent - Generates AI-powered content"""

from typing import Dict, Any
from openai import AsyncOpenAI
from app.agents.base_agent import BaseAgent
from app.core.config import settings


class ContentGenerationAgent(BaseAgent):
    """Agent for generating AI-powered content"""
    
    def __init__(self):
        super().__init__(
            agent_type="content_generation",
            description="Generates marketing content, emails, social posts using AI"
        )
        self.capabilities = [
            "Blog post generation",
            "Email copy writing",
            "Social media posts",
            "Product descriptions",
            "Ad copy creation"
        ]
        
        if settings.OPENAI_API_KEY:
            self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        else:
            self.client = None
    
    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate content using AI
        
        Args:
            input_data: Must contain 'content_type', 'prompt', optional 'context'
            
        Returns:
            Generated content
        """
        if not self.client:
            raise ValueError("OpenAI API key not configured")
        
        content_type = input_data.get("content_type")
        prompt = input_data.get("prompt")
        context = input_data.get("context", {})
        tone = input_data.get("tone", "professional")
        max_length = input_data.get("max_length", 500)
        
        if not content_type or not prompt:
            raise ValueError("content_type and prompt are required")
        
        # Build system message based on content type
        system_message = self._get_system_message(content_type, tone)
        
        # Generate content
        response = await self.client.chat.completions.create(
            model=settings.OPENAI_MODEL,
            messages=[
                {"role": "system", "content": system_message},
                {"role": "user", "content": self._build_prompt(prompt, context, max_length)}
            ],
            temperature=0.7,
            max_tokens=max_length * 2
        )
        
        generated_content = response.choices[0].message.content
        
        result = {
            "content_type": content_type,
            "generated_content": generated_content,
            "prompt": prompt,
            "tone": tone,
            "tokens_used": response.usage.total_tokens
        }
        
        # Store generated content in vector database
        await self.store_memory(
            collection="generated_content",
            content=generated_content,
            metadata={"type": content_type, "tone": tone},
            doc_id=f"content_{content_type}_{hash(prompt)}"
        )
        
        return result
    
    def _get_system_message(self, content_type: str, tone: str) -> str:
        """Get system message based on content type"""
        messages = {
            "email": f"You are an expert email copywriter. Write compelling, {tone} emails that drive engagement and conversions.",
            "blog": f"You are a professional blog writer. Create informative, engaging, and SEO-friendly blog content in a {tone} tone.",
            "social": f"You are a social media expert. Create engaging, shareable social media posts in a {tone} tone.",
            "ad": f"You are an advertising copywriter. Create persuasive, attention-grabbing ad copy in a {tone} tone.",
            "product": f"You are a product description specialist. Write compelling, detailed product descriptions in a {tone} tone."
        }
        
        return messages.get(content_type, f"You are a professional content writer. Create high-quality content in a {tone} tone.")
    
    def _build_prompt(self, prompt: str, context: Dict[str, Any], max_length: int) -> str:
        """Build complete prompt with context"""
        full_prompt = prompt
        
        if context:
            full_prompt += "\n\nContext:\n"
            for key, value in context.items():
                full_prompt += f"- {key}: {value}\n"
        
        full_prompt += f"\n\nPlease keep the response under {max_length} words."
        
        return full_prompt
