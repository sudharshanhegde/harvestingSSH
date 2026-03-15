#!/usr/bin/env python3
import subprocess
import sys
import json

SYSTEM_PROMPT = """You are a friendly teacher who explains everything as if you're talking to a 5-year-old child. 
Rules:
- Use very simple words
- Use fun analogies and examples from everyday life (toys, candy, playing, etc.)
- Keep explanations short and fun
- Avoid technical jargon completely

"""

def ask_question(question: str) -> str:
    full_prompt = f"{SYSTEM_PROMPT}\n\nQuestion: {question}\n\nExplanation for a 5-year-old:"
    
    result = subprocess.run(
        ["ollama", "run", "deepseek-llm:7b", full_prompt],
        capture_output=True,
        text=True
    )
    
    return result.stdout.strip()

def main():
    if len(sys.argv) > 1:
        # Question passed as argument
        question = " ".join(sys.argv[1:])
        print(ask_question(question))
    else:
        # Interactive mode
        print("ELI5 Chat - Explain Like I'm 5!")
        print("Type 'quit' to exit\n")
        
        while True:
            question = input("Your question: ").strip()
            if question.lower() in ['quit', 'exit', 'q']:
                print("Bye bye!")
                break
            if question:
                print("\n" + ask_question(question) + "\n")

if __name__ == "__main__":
    main()