from transformers import AutoModelForCausalLM, AutoTokenizer, pipeline
import torch
import warnings
from datetime import datetime, timedelta

# Suppress warnings
warnings.filterwarnings("ignore")

MODEL_ID = "microsoft/Phi-3-mini-4k-instruct"

class ChatEngine:
    def __init__(self):
        self.model = None
        self.tokenizer = None
        self.pipe = None
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        print(f"Initializing ChatEngine on {self.device}...")

    def load_model(self):
        if self.model:
            return
        
        try:
            print(f"Loading model {MODEL_ID}...")
            # Use float16 if cuda, else float32
            torch_dtype = torch.float16 if self.device == "cuda" else torch.float32
            
            self.tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)
            self.model = AutoModelForCausalLM.from_pretrained(
                MODEL_ID, 
                device_map=self.device, 
                torch_dtype=torch_dtype, 
                attn_implementation="eager"
            )
            
            print("Model loaded successfully.")
        except Exception as e:
            print(f"Error loading model: {e}")
            raise RuntimeError("Could not load Phi model. Please check internet connection for first run or disk space.")

    def generate_response(self, user_input, history=[]):
        if not self.model:
            self.load_model()

        now = datetime.now()
        current_time_str = now.strftime("%Y-%m-%d %H:%M:%S")

        # System prompt with time context
        system_prompt = f"""You are a helpful offline assistant named Phi.
Current Date and Time: {current_time_str}.

RULES:
1. If the user asks to set a reminder/alarm, you MUST output valid JSON ONLY in this format:
{{"action": "set_reminder", "time_iso": "YYYY-MM-DDTHH:MM:SS", "task": "..."}}
Calculate the precise ISO time based on the Current Time provided.
2. If it is casually chatting, just reply normally as a helpful assistant. Do not use JSON.
"""
        
        # Format conversation
        messages = [{"role": "system", "content": system_prompt}]
        messages.append({"role": "user", "content": user_input})

        # Apply chat template
        prompt = self.tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
        
        # Tokenize
        inputs = self.tokenizer(prompt, return_tensors="pt").to(self.device)

        # Generate
        print("Generating response...", end="", flush=True)
        start = datetime.now()
        with torch.no_grad():
            outputs = self.model.generate(
                **inputs,
                max_new_tokens=256,
                do_sample=True,
                temperature=0.7,
                top_p=0.9,
                use_cache=True 
            )
        print(f" Done in {(datetime.now() - start).total_seconds():.1f}s")

        # Decode (skipping prompt)
        generated_ids = outputs[0][inputs['input_ids'].shape[1]:]
        response = self.tokenizer.decode(generated_ids, skip_special_tokens=True)
        
        return response

chat_engine = ChatEngine()
