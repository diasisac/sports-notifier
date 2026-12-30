#!/usr/bin/env python3
"""
Lista modelos disponíveis do Gemini
"""
import os
from dotenv import load_dotenv
import google.generativeai as genai

load_dotenv()

api_key = os.getenv('GEMINI_API_KEY')

if not api_key:
    print("❌ GEMINI_API_KEY não configurada!")
    exit(1)

genai.configure(api_key=api_key)

print("🔍 Listando modelos disponíveis do Gemini:")
print("=" * 60)

for model in genai.list_models():
    if 'generateContent' in model.supported_generation_methods:
        print(f"\n✅ {model.name}")
        print(f"   Display: {model.display_name}")
        print(f"   Descrição: {model.description[:80] if model.description else 'N/A'}...")

print("\n" + "=" * 60)
