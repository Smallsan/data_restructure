
import json
import msgpack
import random
import time

def filter_jlpt_kanji():
    """Filter kanji to keep only N1-N5 levels and create a smaller MessagePack file."""
    print("Loading original JSON file...")
    with open("kanjiapi_full.json", "r", encoding="utf-8") as f:
        data = json.load(f)
    
    # Access the "kanjis" key which contains the actual kanji data
    if "kanjis" in data:
        kanji_dict = data["kanjis"]
        print(f"Original dataset contains {len(kanji_dict)} kanji")
    else:
        print("No 'kanjis' key found in JSON")
        return {}
    
    # Filter for JLPT levels 1-5 (numeric format), excluding null values
    filtered_data = {}
    jlpt_levels = [1, 2, 3, 4, 5]  # N1=1, N2=2, N3=3, N4=4, N5=5
    
    for kanji_char, kanji_data in kanji_dict.items():
        if isinstance(kanji_data, dict) and "jlpt" in kanji_data:
            jlpt_value = kanji_data["jlpt"]
            # Only include kanji with valid JLPT levels (not null)
            if jlpt_value in jlpt_levels:
                filtered_data[kanji_char] = kanji_data
    
    print(f"Filtered dataset contains {len(filtered_data)} kanji (JLPT 1-5 only)")
    
    if len(filtered_data) > 0:
        # Save filtered data as JSON
        with open("kanji_jlpt_only.json", "w", encoding="utf-8") as f:
            json.dump(filtered_data, f, ensure_ascii=False, indent=2)
        
        # Save filtered data as MessagePack
        with open("kanji_jlpt_only.msgpack", "wb") as f:
            msgpack.pack(filtered_data, f)
        
        print("Created filtered files:")
        print("- kanji_jlpt_only.json")
        print("- kanji_jlpt_only.msgpack")
        
        # Show breakdown by level
        level_counts = {}
        for kanji_data in filtered_data.values():
            level = kanji_data["jlpt"]
            level_counts[level] = level_counts.get(level, 0) + 1
        
        print("\nBreakdown by JLPT level:")
        for level in sorted(level_counts.keys()):
            print(f"  N{level}: {level_counts[level]} kanji")
        
        # Show file sizes
        import os
        original_size = os.path.getsize("kanjiapi_full.json")
        filtered_json_size = os.path.getsize("kanji_jlpt_only.json")
        filtered_msgpack_size = os.path.getsize("kanji_jlpt_only.msgpack")
        
        print(f"\nFile size comparison:")
        print(f"  Original JSON: {original_size:,} bytes ({original_size/1024/1024:.1f} MB)")
        print(f"  Filtered JSON: {filtered_json_size:,} bytes ({filtered_json_size/1024/1024:.1f} MB)")
        print(f"  Filtered MessagePack: {filtered_msgpack_size:,} bytes ({filtered_msgpack_size/1024/1024:.1f} MB)")
        print(f"  Size reduction: {100*(1-filtered_msgpack_size/original_size):.1f}%")
        
    else:
        print("No JLPT kanji found. Check the data structure.")
    
    return filtered_data

def display_random_kanji(filename="kanji_jlpt_only.msgpack", n=3):
    """Display random kanji from the filtered dataset."""
    try:
        with open(filename, "rb") as f:
            data = msgpack.unpack(f, raw=False)
        
        if isinstance(data, dict) and len(data) > 0:
            kanji_list = list(data.keys())
            selected = random.sample(kanji_list, min(n, len(kanji_list)))
            
            print(f"\n--- Random {len(selected)} JLPT Kanji ---")
            for kanji in selected:
                info = data[kanji]
                jlpt_level = info.get("jlpt", "Unknown")
                meanings = info.get("meanings", [])
                kun_readings = info.get("kun_readings", [])
                on_readings = info.get("on_readings", [])
                
                print(f"Kanji: {kanji} (JLPT N{jlpt_level})")
                if meanings:
                    print(f"Meanings: {', '.join(meanings[:3])}")
                if kun_readings:
                    print(f"Kun: {', '.join(kun_readings[:3])}")
                if on_readings:
                    print(f"On: {', '.join(on_readings[:3])}")
                print()
        else:
            print("No kanji data found.")
    except FileNotFoundError:
        print(f"File {filename} not found. Run filter_jlpt_kanji() first.")

def get_kanji_by_level(level=5, filename="kanji_jlpt_only.msgpack"):
    """Get all kanji for a specific JLPT level (1=N1, 5=N5)."""
    try:
        with open(filename, "rb") as f:
            data = msgpack.unpack(f, raw=False)
        
        level_kanji = []
        for kanji, info in data.items():
            if info.get("jlpt") == level:
                level_kanji.append(kanji)
        
        print(f"\n--- JLPT N{level} Kanji ({len(level_kanji)} total) ---")
        print("".join(level_kanji[:50]))  # Show first 50 kanji
        if len(level_kanji) > 50:
            print(f"... and {len(level_kanji) - 50} more")
        
        return level_kanji
    except FileNotFoundError:
        print(f"File {filename} not found. Run filter_jlpt_kanji() first.")
        return []

if __name__ == "__main__":
    # Filter the dataset to N1-N5 only
    filter_jlpt_kanji()
    
    # Display some random JLPT kanji
    display_random_kanji()
    
    # Show N5 kanji (easiest level, level=5)
    get_kanji_by_level(5)
