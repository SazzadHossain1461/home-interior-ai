"""
Recommendation service using Pinterest Home Decor dataset.
Provides search, filtering, and recommendation features based on the dataset.
"""
from typing import List, Optional, Dict
from datasets import load_dataset
from PIL import Image
import os

# Cache dataset globally
_dataset = None

def get_dataset():
    """Load and cache Pinterest dataset."""
    global _dataset
    if _dataset is None:
        print("Loading Pinterest Home Decor dataset...")
        _dataset = load_dataset("tellif/pinterest_home_decor_dataset", split="train")
        print(f"Loaded {len(_dataset)} decor examples")
    return _dataset

def search_by_style(style: str, limit: int = 10) -> List[Dict]:
    """
    Search dataset for images matching a style keyword.
    
    Args:
        style: Style keyword (e.g., "traditional", "minimal", "scandinavian")
        limit: Maximum number of results
    
    Returns:
        List of matching image dictionaries
    """
    dataset = get_dataset()
    results = []
    
    style_lower = style.lower()
    
    for item in dataset:
        # Search in text/caption fields
        text_content = ""
        if "text" in item:
            text_content = str(item["text"]).lower()
        if "caption" in item:
            text_content += " " + str(item["caption"]).lower()
        
        if style_lower in text_content:
            results.append({
                "image": item.get("image"),
                "text": item.get("text", item.get("caption", "")),
                "style": style
            })
            if len(results) >= limit:
                break
    
    return results

def get_recommendations_by_style(style: str, limit: int = 5) -> List[Dict]:
    """
    Get style-based recommendations from the dataset.
    Similar to search but with more curated matching.
    """
    return search_by_style(style, limit=limit)

def get_trending_styles(limit: int = 10) -> List[Dict]:
    """
    Extract trending/common styles from the dataset.
    Returns most common style keywords.
    """
    dataset = get_dataset()
    style_counts = {}
    
    for item in dataset:
        text = str(item.get("text", item.get("caption", ""))).lower()
        
        # Simple keyword extraction (can be improved with NLP)
        keywords = ["traditional", "minimal", "modern", "scandinavian", "cyberpunk", 
                   "rustic", "industrial", "bohemian", "vintage", "contemporary"]
        
        for keyword in keywords:
            if keyword in text:
                style_counts[keyword] = style_counts.get(keyword, 0) + 1
    
    # Sort by count
    sorted_styles = sorted(style_counts.items(), key=lambda x: x[1], reverse=True)
    return [{"style": style, "count": count} for style, count in sorted_styles[:limit]]

def get_random_inspirations(limit: int = 5) -> List[Dict]:
    """
    Get random inspiration images from the dataset.
    """
    import random
    dataset = get_dataset()
    indices = random.sample(range(len(dataset)), min(limit, len(dataset)))
    
    return [{
        "image": dataset[i].get("image"),
        "text": dataset[i].get("text", dataset[i].get("caption", ""))
    } for i in indices]
