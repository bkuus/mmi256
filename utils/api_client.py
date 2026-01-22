import os
import base64
import sys
from openai import OpenAI

# Initialize OpenAI Client
client = OpenAI()

def _get_b64_header(b64_data):
    """Helper to ensure data URI header is present."""
    if b64_data.startswith("data:image"):
        return b64_data
    return f"data:image/png;base64,{b64_data}"

def _get_error_image_b64():
    """
    Attempts to load 'assets/error.jpg' to return as a visual error indicator.
    Returns None if file doesn't exist.
    """
    path = os.path.join("assets", "error.jpg")
    
    if os.path.exists(path):
        try:
            with open(path, "rb") as image_file:
                encoded_string = base64.b64encode(image_file.read()).decode('utf-8')
            return f"data:image/jpeg;base64,{encoded_string}"
        except Exception as e:
            print(f"Failed to load error.jpg: {e}", file=sys.stderr, flush=True)
    return None

# Scratch Gen
def generate_scratch(subject, style, pos_prompt, neg_prompt, pos_weight=1.5, neg_weight=-1.6, example_pair=(None, None), history=[]):
    if not client.api_key:
        return _get_error_image_b64()

    prompt_text = f"Subject: (({subject}:1.2)). "

    # --- Paired Image Prompting Logic ---
    if example_pair[0] and example_pair[1]:
        try:
            messages = [{"role": "system", "content": "You are an expert at analyzing visual style transformations. Analyze the difference between the first image (Input) and the second image (Output). Concisely describe the visual transformation or style applied in the Output relative to the Input, so that it can be applied to a new image."}]
            if history: messages.extend(history)
            messages.append({
                "role": "user",
                "content": [
                    {"type": "text", "text": "Input Image:"},
                    {"type": "image_url", "image_url": {"url": example_pair[0]}},
                    {"type": "text", "text": "Output Image:"},
                    {"type": "image_url", "image_url": {"url": example_pair[1]}},
                ]
            })
            
            response = client.chat.completions.create(
                model="gpt-4o",
                messages=messages,
                max_tokens=100
            )
            task_description = response.choices[0].message.content
            prompt_text += f" Apply the following visual style/transformation: (({task_description}:1.5)). "
        except Exception as e:
            print(f"ERROR: Failed to analyze paired images: {e}", file=sys.stderr, flush=True)

    if style: prompt_text += f"Visual Style: (({style}:1.4)). "
    
    # Updated to use dynamic weights
    if pos_prompt: prompt_text += f"Must include: (({pos_prompt}:{pos_weight})). "
    if neg_prompt: prompt_text += f"Avoid: (({neg_prompt}:{neg_weight}))."

    try:
        response = client.images.generate(
            model="dall-e-3",
            prompt=prompt_text,
            size="1024x1024",
            quality="standard",
            n=1,
            response_format="b64_json"
        )
        b64_json = response.data[0].b64_json
        return _get_b64_header(b64_json)

    except Exception as e:
        print(f"API Error (Generate Scratch): {e}", file=sys.stderr, flush=True)
        return _get_error_image_b64()

# Style Gen
def generate_with_style(ref_image, subject, pos_prompt, neg_prompt, pos_weight=1.5, neg_weight=-1.5, example_pair=(None, None), history=[]):
    if not client.api_key:
        err_img = _get_error_image_b64()
        return err_img if err_img else ref_image 

    # Verify input data is valid base64
    if not ref_image or not ref_image.startswith("data:image"):
        return _get_error_image_b64()

    try:
        # --- Logic Branch: Paired Prompting vs Standard Style ---
        if example_pair[0] and example_pair[1]:
            # 1a. Analyze CONTENT of Reference
            content_msgs = [{"role": "system", "content": "Describe the content, setting, and main subject of this image concisely. Ensure the description is good enough such that an image generator can replicate it exactly."}]
            if history: content_msgs.extend(history)
            content_msgs.append({
                "role": "user",
                "content": [
                    {"type": "text", "text": "Describe the content."},
                    {"type": "image_url", "image_url": {"url": ref_image}}
                ]
            })

            content_response = client.chat.completions.create(
                model="gpt-4o",
                messages=content_msgs,
                max_tokens=100
            )
            content_desc = content_response.choices[0].message.content

            # 1b. Analyze TASK from Pair
            task_msgs = [{"role": "system", "content": "Analyze the visual transformation between the Input image and Output image. Concisely describe this specific task (e.g., 'convert to oil painting', 'remove rain', 'apply edge detection') for an image generator.  Ensure an image generator can replicate this exact style on an original image."}]
            if history: task_msgs.extend(history)
            task_msgs.append({
                "role": "user",
                "content": [
                    {"type": "text", "text": "Input:"},
                    {"type": "image_url", "image_url": {"url": example_pair[0]}},
                    {"type": "text", "text": "Output:"},
                    {"type": "image_url", "image_url": {"url": example_pair[1]}},
                ]
            })

            task_response = client.chat.completions.create(
                model="gpt-4o",
                messages=task_msgs,
                max_tokens=100
            )
            style_desc = task_response.choices[0].message.content
            
            # Combine for the final prompt
            full_prompt = f"Subject: {content_desc}. (({subject})). Transformation/Style: (({style_desc}:10))"

        else:
            # Standard Method: Analyze the reference image STYLE
            style_msgs = [{"role": "system", "content": "Analyze the artistic style of this image in 1 sentence. Ensure the style is clear enough for style replication."}]
            if history: style_msgs.extend(history)
            style_msgs.append({
                "role": "user",
                "content": [
                    {"type": "text", "text": "Describe the style for an image generator. Ensure the style is clear enough for style replication."},
                    {"type": "image_url", "image_url": {"url": ref_image}}
                ]
            })

            style_response = client.chat.completions.create(
                model="gpt-4o",
                messages=style_msgs,
                max_tokens=100
            )
            style_desc = style_response.choices[0].message.content
            
            # Standard prompt structure
            full_prompt = f"Subject: (({subject}:10)). Visual Style: (({style_desc}:10))"

        # 2. Add Constraints
        if pos_prompt: full_prompt += f" (({pos_prompt}:{pos_weight}))"
        if neg_prompt: full_prompt += f" (({neg_prompt}:{neg_weight}))"

        gen_response = client.images.generate(
            model="dall-e-3",
            prompt=full_prompt,
            size="1024x1024",
            response_format="b64_json"
        )
        
        return _get_b64_header(gen_response.data[0].b64_json)

    except Exception as e:
        print(f"API Error (Style Transfer): {e}", file=sys.stderr, flush=True)
        err_img = _get_error_image_b64()
        return err_img if err_img else ref_image

# Image as Text
def analyze_elements(image_data, task_type, custom_text=None, history=[]):
    if not client.api_key: 
        return "Error: API Key missing."

    base_prompts = {
        'objects': "List all distinct objects identified in this image.",
        'colors': "Describe the color palette and dominant hex codes.",
        'style': "Analyze the artistic style, medium, and technique.",
        'custom': custom_text
    }
    prompt = base_prompts.get(task_type, custom_text)
    
    messages = [{"role": "system", "content": "You are a computer vision expert."}]
    if history: messages.extend(history)
    messages.append({
        "role": "user",
        "content": [
            {"type": "text", "text": prompt},
            {"type": "image_url", "image_url": {"url": image_data}}
        ]
    })

    try:
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=messages,
            max_tokens=500
        )
        return response.choices[0].message.content
    except Exception as e:
        print(f"API Error (Analysis): {e}", file=sys.stderr, flush=True)
        return f"API Error: {e}"

# CoI
def visual_reasoning(image_data, question, history=[]):
    if not client.api_key: 
        return "Error: API Key missing."
    
    try:
        # Step 1: GPT-4o generates a prompt for DALL-E 3
        prompt_gen_messages = [
            {"role": "system", "content": "You are a visual reasoning engine. Your goal is to convert an abstract user query into a literal, descriptive image prompt for DALL-E 3. This image will serve as a visual aid (a mental image) to help answer the question."},
            {"role": "user", "content": f"User Query: {question}\n\nCreate a detailed DALL-E 3 prompt to visualize the core elements of this query so it can be analyzed visually."}
        ]
        
        prompt_response = client.chat.completions.create(
            model="gpt-4o",
            messages=prompt_gen_messages,
            max_tokens=200
        )
        dalle_prompt = prompt_response.choices[0].message.content

        # Step 2: DALL-E 3 generates the image
        image_response = client.images.generate(
            model="dall-e-3",
            prompt=dalle_prompt,
            size="1024x1024",
            response_format="b64_json"
        )
        generated_image_b64 = _get_b64_header(image_response.data[0].b64_json)

        # Step 3: GPT-4o Vision analyzes the generated image to answer the query
        system_instr = (
            "You are a visual reasoning engine employing the Chain of Images (CoI) approach. "
            "You have just generated a visualization (provided below) to help solve the user's query. "
            "Analyze your own visual output to provide a reasoned text response."
        )

        analysis_messages = [{"role": "system", "content": system_instr}]
        if history: analysis_messages.extend(history)
        
        analysis_messages.append({
            "role": "user",
            "content": [
                {"type": "text", "text": f"Original Question: {question}\n\nI have generated this visual aid to help think through the problem. Based on this visualization, here is the answer:"},
                {"type": "image_url", "image_url": {"url": generated_image_b64}}
            ]
        })

        final_response = client.chat.completions.create(
            model="gpt-4o",
            messages=analysis_messages
        )
        return final_response.choices[0].message.content, generated_image_b64

    except Exception as e:
        print(f"API Error (Chain of Images): {e}", file=sys.stderr, flush=True)
        return f"Visual Reasoning Error: {e}"

# DDCoT & GoT
def simple_vqa(image_data, question, thinking, history=[]):
    if not client.api_key: 
        return "Error: API Key missing."

    # DEFAULT TO DDCoT (Handles cases where 'thinking' is 'brief' or None)
    system_instr = (
        "You are a visual reasoning engine utilizing Duty-Distinct Chain-of-Thought (DDCoT). "
        "Your goal is to mitigate hallucinations by differentiating between reasoning duties "
        "and visual recognition duties. Follow the procedure internally and provide a concise "
        "justification with the final answer."
        "Explain the structure of your answer to the user before giving your answer. "
        "Be proud of your answer, and show the final solution clearly."
    )
    user_prompt = (
        f"User question: {question}\n\n"
        "Procedure:\n"
        "1. DECONSTRUCTION: Break the question into necessary sub-questions.\n"
        "2. NEGATIVE-SPACE: Identify which sub-questions require visual recognition. "
        "Assume initially that you cannot see the image and mark these as 'Uncertain'.\n"
        "3. VISUAL RECOGNITION: Use the provided image to resolve the 'Uncertain' sub-questions.\n"
        "4. JOINT REASONING: Integrate non-visual knowledge with visual findings to produce "
        "a final answer."
    )

    # Override for GoT
    if thinking == "got":
        system_instr = (
            "You are a visual reasoning engine utilizing Graph-of-Thought (GoT). "
            "Human thinking is non-linear; model this problem as a graph rather than a sequential chain."
            "Explain the structure of your answer to the user before giving your answer. "
            "Explain the structure of your answer to the user before giving your answer. "
            "Be proud of your answer, and show the final solution clearly."
        )
        user_prompt = (
            f"Question: {question}\n\n"
            "Follow these steps to build a thought graph:\n"
            "1. NODES: Extract key 'thought units' (concepts, objects, or attributes) from the question and image.\n"
            "2. EDGES: Define the non-linear connections and deductive relationships between these units.\n"
            "3. GRAPH REASONING: Traverse this graph to make leaps between ideas and find connections.\n"
            "4. FINAL ANSWER: Provide a solution derived from the structural information of this thought graph."
        )

    messages = [{"role": "system", "content": system_instr}]
    if history: messages.extend(history)
    messages.append({
        "role": "user",
        "content": [
            {"type": "text", "text": user_prompt},
            {"type": "image_url", "image_url": {"url": image_data}}
        ]
    })

    try:
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=messages
        )
        return response.choices[0].message.content
    except Exception as e:
        print(f"API Error (VQA): {e}", file=sys.stderr, flush=True)
        return f"API Error: {e}"

# 1col 4o
def direct_generation(prompt, ref_image=None):
    if not client.api_key:
        return _get_error_image_b64()

    final_prompt = prompt

    if ref_image:
        try:
            analysis_response = client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {"role": "system", "content": "Describe the visual style, medium, and key elements of this image concisely to help an image generator recreate a variant of it."},
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": "Analyze this image."},
                            {"type": "image_url", "image_url": {"url": ref_image}}
                        ]
                    }
                ],
                max_tokens=150
            )
            image_context = analysis_response.choices[0].message.content
            final_prompt = f"{prompt}. Visual Context from uploaded image: {image_context}"
        except Exception as e:
            print(f"Warning: Failed to analyze reference image: {e}", file=sys.stderr, flush=True)

    try:
        response = client.images.generate(
            model="dall-e-3",
            prompt=final_prompt,
            size="1024x1024",
            quality="standard",
            n=1,
            response_format="b64_json"
        )
        b64_json = response.data[0].b64_json
        return _get_b64_header(b64_json)

    except Exception as e:
        print(f"API Error (Generation): {e}", file=sys.stderr, flush=True)
        return _get_error_image_b64()

# 1col D3
def direct_chat(prompt, image_data=None, history=[]):
    if not client.api_key: 
        return "Error: API Key missing."

    messages = [{"role": "system", "content": "You are a helpful AI assistant."}]
    
    if history:
        messages.extend(history)
    
    user_content = [{"type": "text", "text": prompt}]
    
    if image_data:
        user_content.append({"type": "image_url", "image_url": {"url": image_data}})

    messages.append({"role": "user", "content": user_content})

    try:
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=messages
        )
        return response.choices[0].message.content
    except Exception as e:
        print(f"API Error (Chat): {e}", file=sys.stderr, flush=True)
        return f"API Error: {e}"