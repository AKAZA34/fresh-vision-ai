"""Storage, preservation, and shelf-life guidance for FreshVision AI.

Note: These recommendations provide general household food-storage guidance
tailored to the AI-detected food item and freshness condition. Shelf-life values
are general ESTIMATES based on typical home storage, not laboratory measurements.
Always inspect food directly using sight, smell, and texture before consuming.
"""

from typing import Dict, List

PRODUCE_GUIDANCE: Dict[str, Dict[str, str]] = {
    "General Produce": {
        "ideal_storage": "Store cool, dry produce in a ventilated basket and moisture-sensitive items in the refrigerator crisper drawer.",
        "temp": "1–4°C (34–40°F) for chilled produce; 12–18°C for pantry produce.",
        "extra_tip": "Keep produce unwashed until just before use to prevent excess surface moisture.",
        "preservation": "Chop and freeze surplus firm produce on a baking sheet, or use aging items quickly in soups and stir-fries.",
        "shelf_fresh": "3–7 days depending on variety (estimate)",
        "shelf_moderate": "1–2 days — inspect closely before use (estimate)",
    },
    "Apple": {
        "ideal_storage": "Store in the refrigerator crisper drawer inside a perforated bag.",
        "temp": "1–4°C (34–40°F) with high humidity.",
        "extra_tip": "Apples release ethylene gas — keep them separated from leafy greens, cucumbers, and carrots.",
        "preservation": "Slice and toss lightly with lemon juice before freezing, or simmer into applesauce/compote.",
        "shelf_fresh": "3–6 weeks refrigerated (estimate)",
        "shelf_moderate": "3–5 days — best cooked or baked soon (estimate)",
    },
    "Banana": {
        "ideal_storage": "Keep at room temperature out of direct sunlight; refrigerate only after reaching desired ripeness.",
        "temp": "15–20°C (59–68°F) on the counter.",
        "extra_tip": "Wrap stems loosely to slow browning and separate ripe bananas from other fruits.",
        "preservation": "Peel, slice, and freeze in airtight bags for smoothies or baking (up to 3 months).",
        "shelf_fresh": "4–7 days at room temperature (estimate)",
        "shelf_moderate": "1–3 days — ideal for banana bread or smoothies (estimate)",
    },
    "Orange": {
        "ideal_storage": "Store short-term on the counter or in a mesh bag inside the refrigerator for longer freshness.",
        "temp": "4–8°C (39–46°F) chilled.",
        "extra_tip": "Keep citrus rinds dry and ventilated to avoid surface mold.",
        "preservation": "Juice and freeze in ice-cube trays, or zest the peel before freezing.",
        "shelf_fresh": "2–3 weeks refrigerated (estimate)",
        "shelf_moderate": "2–4 days — inspect for soft spots first (estimate)",
    },
    "Lemon": {
        "ideal_storage": "Refrigerate whole lemons in a sealed breathable bag to keep rinds from drying.",
        "temp": "4–8°C (39–46°F).",
        "extra_tip": "Once cut, wrap tightly and use within a few days.",
        "preservation": "Freeze juice in cube trays or preserve wedges with kosher salt.",
        "shelf_fresh": "3–4 weeks refrigerated (estimate)",
        "shelf_moderate": "3–5 days — check peel for soft patches (estimate)",
    },
    "Lime": {
        "ideal_storage": "Keep in the refrigerator crisper drawer inside a lightly sealed bag.",
        "temp": "4–8°C (39–46°F).",
        "extra_tip": "Avoid warm direct sunlight, which dries out the peel and turns it yellow.",
        "preservation": "Freeze fresh lime juice and grated zest for cooking and drinks.",
        "shelf_fresh": "2–4 weeks refrigerated (estimate)",
        "shelf_moderate": "2–4 days (estimate)",
    },
    "Mango": {
        "ideal_storage": "Ripen on the counter at room temperature, then refrigerate once gently soft.",
        "temp": "18–22°C to ripen; 4–8°C once ripe.",
        "extra_tip": "Avoid refrigerating unripe green mangoes, which causes chilling injury.",
        "preservation": "Cube ripe mango flesh and freeze flat on parchment paper for smoothies and desserts.",
        "shelf_fresh": "4–7 days once ripe & chilled (estimate)",
        "shelf_moderate": "1–2 days — inspect near stem (estimate)",
    },
    "Strawberry": {
        "ideal_storage": "Store unwashed in a single layer inside a breathable, paper-towel-lined container.",
        "temp": "0–2°C (32–36°F).",
        "extra_tip": "Remove any crushed or moldy berries immediately to stop spread.",
        "preservation": "Hull, wash gently, pat dry, and freeze flat on a tray for long-term use.",
        "shelf_fresh": "3–5 days refrigerated (estimate)",
        "shelf_moderate": "Within 24 hours — discard any fuzzy berries (estimate)",
    },
    "Blueberry": {
        "ideal_storage": "Keep unwashed in a dry, vented container lined with a paper towel in the fridge.",
        "temp": "0–2°C (32–36°F).",
        "extra_tip": "Wash right before eating so moisture does not cause premature mold.",
        "preservation": "Freeze unwashed berries flat, then transfer to a freezer bag.",
        "shelf_fresh": "5–10 days refrigerated (estimate)",
        "shelf_moderate": "1–2 days — inspect for wrinkled or soft berries (estimate)",
    },
    "Raspberry": {
        "ideal_storage": "Refrigerate unwashed in a shallow container lined with absorbent paper towels.",
        "temp": "0–2°C (32–36°F).",
        "extra_tip": "Handle gently; raspberries spoil quickly when stacked or damp.",
        "preservation": "Flash-freeze in a single layer or cook into a quick berry compote.",
        "shelf_fresh": "2–3 days refrigerated (estimate)",
        "shelf_moderate": "Use today if free of mold or moisture (estimate)",
    },
    "Blackberry": {
        "ideal_storage": "Store unwashed in a dry, ventilated container in the coldest fridge shelf.",
        "temp": "0–2°C (32–36°F).",
        "extra_tip": "Discard leaking or fuzzy berries promptly.",
        "preservation": "Freeze in a single layer or simmer into jam or sauce.",
        "shelf_fresh": "2–4 days refrigerated (estimate)",
        "shelf_moderate": "Use within 24 hours after inspection (estimate)",
    },
    "Grapes": {
        "ideal_storage": "Store unwashed in a perforated bag inside the refrigerator crisper drawer.",
        "temp": "0–2°C (32–36°F).",
        "extra_tip": "Keep away from strong-smelling foods like onions because grapes absorb odors.",
        "preservation": "Wash, dry completely, remove stems, and freeze for chilled snacks.",
        "shelf_fresh": "7–14 days refrigerated (estimate)",
        "shelf_moderate": "2–3 days — trim dry stems & inspect soft berries (estimate)",
    },
    "Watermelon": {
        "ideal_storage": "Keep whole watermelon in a cool spot; refrigerate cut pieces in an airtight container.",
        "temp": "10–15°C whole; 1–4°C cut.",
        "extra_tip": "Wash the outer rind before slicing so surface dirt does not transfer inside.",
        "preservation": "Cube cut melon and freeze for blended drinks or sorbet.",
        "shelf_fresh": "7–10 days whole; 3–4 days cut & chilled (estimate)",
        "shelf_moderate": "1–2 days if firm and odor-free (estimate)",
    },
    "Pineapple": {
        "ideal_storage": "Keep whole pineapple cool for 1–2 days; refrigerate peeled/cut chunks in airtight containers.",
        "temp": "7–10°C whole; 1–4°C cut.",
        "extra_tip": "Smell the base: a sour or fermented odor indicates spoilage.",
        "preservation": "Freeze diced pineapple chunks in airtight bags for smoothies.",
        "shelf_fresh": "3–5 days whole; 4–5 days cut & chilled (estimate)",
        "shelf_moderate": "1–2 days — inspect for dark fermented spots (estimate)",
    },
    "Papaya": {
        "ideal_storage": "Ripen at room temperature until skin turns mostly yellow-orange, then refrigerate.",
        "temp": "18–22°C ripening; 4–8°C ripe.",
        "extra_tip": "Store cut papaya wrapped tightly with lime juice to slow softening.",
        "preservation": "Dice and freeze ripe chunks for smoothies.",
        "shelf_fresh": "3–5 days ripe & chilled (estimate)",
        "shelf_moderate": "1–2 days — check for sour smell (estimate)",
    },
    "Pomegranate": {
        "ideal_storage": "Store whole fruit in a cool dry spot or inside the refrigerator for longer life.",
        "temp": "1–4°C chilled.",
        "extra_tip": "Refrigerate extracted arils in an airtight container and use within 4–5 days.",
        "preservation": "Freeze dry arils flat on a baking sheet for several months.",
        "shelf_fresh": "3–6 weeks whole & chilled (estimate)",
        "shelf_moderate": "3–5 days — check inside arils before eating (estimate)",
    },
    "Pear": {
        "ideal_storage": "Ripen at room temperature, checking gently near the neck; refrigerate once ripe.",
        "temp": "1–4°C once ripe.",
        "extra_tip": "Pears ripen from the inside out—chill promptly once the neck yields slightly.",
        "preservation": "Poach or slice with lemon juice and freeze for desserts.",
        "shelf_fresh": "5–10 days ripe & chilled (estimate)",
        "shelf_moderate": "1–3 days — ideal for poaching or baking (estimate)",
    },
    "Peach": {
        "ideal_storage": "Keep unripe peaches stem-side down on the counter; refrigerate once aromatic and slightly soft.",
        "temp": "1–4°C ripe.",
        "extra_tip": "Keep in a single layer to prevent bruising.",
        "preservation": "Blanch briefly to peel, slice, coat lightly in lemon juice, and freeze.",
        "shelf_fresh": "3–5 days ripe & chilled (estimate)",
        "shelf_moderate": "1–2 days — best cooked or blended (estimate)",
    },
    "Plum": {
        "ideal_storage": "Ripen firm plums at room temperature, then store in the fridge crisper.",
        "temp": "1–4°C ripe.",
        "extra_tip": "Avoid stacking plums tightly once soft.",
        "preservation": "Halve, pit, and freeze or simmer into compote.",
        "shelf_fresh": "4–7 days ripe & chilled (estimate)",
        "shelf_moderate": "1–2 days (estimate)",
    },
    "Cherry": {
        "ideal_storage": "Store unwashed with stems attached in a breathable container in the refrigerator.",
        "temp": "0–2°C (32–36°F).",
        "extra_tip": "Leaving stems on helps slow moisture loss and spoilage.",
        "preservation": "Pit cherries and freeze flat on a tray for baking or smoothies.",
        "shelf_fresh": "4–7 days refrigerated (estimate)",
        "shelf_moderate": "1–2 days — discard split or soft cherries (estimate)",
    },
    "Kiwi": {
        "ideal_storage": "Keep firm kiwis on the counter to ripen; refrigerate ripe fruit to hold freshness.",
        "temp": "0–4°C ripe.",
        "extra_tip": "Keep away from apples and bananas if you want to slow ripening.",
        "preservation": "Peel, slice, and freeze for smoothies or fruit bowls.",
        "shelf_fresh": "1–2 weeks ripe & chilled (estimate)",
        "shelf_moderate": "2–3 days — check for wrinkled/mushy areas (estimate)",
    },
    "Avocado": {
        "ideal_storage": "Ripen on the counter; move to the refrigerator once gently yielding to pressure.",
        "temp": "18–22°C ripening; 4–7°C ripe.",
        "extra_tip": "Brush cut avocado with lemon/lime juice and cover tightly to reduce browning.",
        "preservation": "Mash ripe flesh with citrus juice and freeze in airtight bags.",
        "shelf_fresh": "3–5 days ripe & chilled (estimate)",
        "shelf_moderate": "1–2 days — discard stringy/brown-grey flesh (estimate)",
    },
    "Guava": {
        "ideal_storage": "Ripen at room temperature until fragrant, then refrigerate in a breathable bag.",
        "temp": "4–8°C ripe.",
        "extra_tip": "Store away from pungent vegetables.",
        "preservation": "Slice or puree and freeze for juices and jams.",
        "shelf_fresh": "3–5 days ripe & chilled (estimate)",
        "shelf_moderate": "1–2 days (estimate)",
    },
    "Tomato": {
        "ideal_storage": "Store stem-side up at cool room temperature until fully ripe; refrigerate briefly only when very ripe.",
        "temp": "12–18°C (54–64°F) for best flavor.",
        "extra_tip": "Avoid sealing in plastic bags while ripening so airflow prevents mold.",
        "preservation": "Cook down into tomato sauce and freeze or jar safely.",
        "shelf_fresh": "4–7 days on counter (estimate)",
        "shelf_moderate": "1–2 days — best cooked in sauces or soups (estimate)",
    },
    "Potato": {
        "ideal_storage": "Keep in a dark, cool, dry, breathable paper bag or basket.",
        "temp": "7–12°C (45–54°F) — avoid refrigerating raw potatoes.",
        "extra_tip": "Store away from onions and trim away any green skin or deep sprouts.",
        "preservation": "Blanch diced or sliced potatoes before freezing.",
        "shelf_fresh": "3–6 weeks cool & dark (estimate)",
        "shelf_moderate": "3–7 days — inspect for soft spots or greening (estimate)",
    },
    "Sweet Potato": {
        "ideal_storage": "Store in a cool, dark, well-ventilated pantry basket—do not refrigerate raw.",
        "temp": "12–16°C (54–60°F).",
        "extra_tip": "Keep dry and handle gently to prevent bruising.",
        "preservation": "Roast or steam, mash or cube, and freeze in airtight containers.",
        "shelf_fresh": "2–4 weeks cool & dry (estimate)",
        "shelf_moderate": "2–5 days — trim minor dry ends (estimate)",
    },
    "Onion": {
        "ideal_storage": "Keep whole onions in a cool, dark, dry mesh basket with steady airflow.",
        "temp": "10–15°C (50–59°F).",
        "extra_tip": "Store away from potatoes to avoid moisture-driven sprouting and rot.",
        "preservation": "Chop and freeze raw diced onions on a tray for fast cooking later.",
        "shelf_fresh": "4–8 weeks cool & dry (estimate)",
        "shelf_moderate": "3–7 days — peel outer layers & inspect core (estimate)",
    },
    "Garlic": {
        "ideal_storage": "Store intact bulbs in a cool, dry, dark, ventilated mesh bag or ceramic keeper.",
        "temp": "12–18°C (54–64°F).",
        "extra_tip": "Do not store garlic in sealed plastic; keep cloves in papery skins until use.",
        "preservation": "Freeze peeled cloves in airtight freezer bags or dry into garlic powder.",
        "shelf_fresh": "1–3 months whole bulbs (estimate)",
        "shelf_moderate": "1–2 weeks — discard soft or moldy cloves (estimate)",
    },
    "Carrot": {
        "ideal_storage": "Remove green tops and refrigerate inside a lightly sealed bag with a dry towel.",
        "temp": "0–4°C (32–39°F).",
        "extra_tip": "Store away from ethylene-producing fruits like apples to prevent bitterness.",
        "preservation": "Slice, blanch for 2–3 minutes, cool in ice water, and freeze.",
        "shelf_fresh": "2–4 weeks refrigerated (estimate)",
        "shelf_moderate": "3–5 days — peel limp skin or cook in soups (estimate)",
    },
    "Bell Pepper": {
        "ideal_storage": "Keep dry and whole in the refrigerator crisper drawer.",
        "temp": "4–7°C (39–45°F).",
        "extra_tip": "Keep sliced peppers wrapped with a dry towel and use within 2–3 days.",
        "preservation": "Core, slice, and freeze directly (no blanching required) for cooking.",
        "shelf_fresh": "7–10 days refrigerated (estimate)",
        "shelf_moderate": "1–3 days — ideal for roasting or stir-fries (estimate)",
    },
    "Chili Pepper": {
        "ideal_storage": "Store unwashed and dry in a paper-towel-lined bag in the refrigerator.",
        "temp": "4–7°C (39–45°F).",
        "extra_tip": "Wipe away condensation inside bags to prevent soft spots.",
        "preservation": "Freeze whole peppers in airtight bags, pickle, or air-dry completely.",
        "shelf_fresh": "1–2 weeks refrigerated (estimate)",
        "shelf_moderate": "2–4 days — discard any slimy pods (estimate)",
    },
    "Cucumber": {
        "ideal_storage": "Wrap loosely in a clean towel or perforated bag on the warmer fridge shelf.",
        "temp": "8–12°C (46–54°F).",
        "extra_tip": "Store separately from tomatoes, apples, and bananas to prevent yellowing.",
        "preservation": "Quick-pickle slices in vinegar brine for 2–3 weeks chilled.",
        "shelf_fresh": "5–7 days refrigerated (estimate)",
        "shelf_moderate": "1–2 days — trim soft ends & inspect smell (estimate)",
    },
    "Zucchini": {
        "ideal_storage": "Keep dry and unwashed in a perforated bag in the refrigerator crisper.",
        "temp": "4–8°C (39–46°F).",
        "extra_tip": "Avoid storing sliced zucchini without airtight sealing.",
        "preservation": "Grate or slice, blanch briefly, squeeze dry, and freeze.",
        "shelf_fresh": "5–7 days refrigerated (estimate)",
        "shelf_moderate": "1–2 days — cook promptly (estimate)",
    },
    "Eggplant": {
        "ideal_storage": "Store cool and dry away from direct sunlight; refrigerate only if needed for a few days.",
        "temp": "10–12°C (50–54°F) ideally.",
        "extra_tip": "Avoid wrapping tightly in plastic wrap, which traps moisture.",
        "preservation": "Roast or grill slices, then freeze or preserve in olive oil for short-term use.",
        "shelf_fresh": "4–7 days cool/chilled (estimate)",
        "shelf_moderate": "1–2 days — check inner flesh for heavy browning (estimate)",
    },
    "Broccoli": {
        "ideal_storage": "Refrigerate unwashed inside a perforated bag or loosely wrapped in damp paper towel.",
        "temp": "0–4°C (32–39°F).",
        "extra_tip": "Watch for yellowing florets or a strong sulfur odor.",
        "preservation": "Cut florets, blanch 2–3 minutes, chill quickly, drain, and freeze.",
        "shelf_fresh": "4–7 days refrigerated (estimate)",
        "shelf_moderate": "1–2 days — trim yellow florets & cook soon (estimate)",
    },
    "Cauliflower": {
        "ideal_storage": "Store unwashed stem-side up in a loosely closed perforated bag in the fridge.",
        "temp": "0–4°C (32–39°F).",
        "extra_tip": "Replace damp paper towels to reduce brown spotting.",
        "preservation": "Blanch florets for 3 minutes, cool completely, and freeze.",
        "shelf_fresh": "5–10 days refrigerated (estimate)",
        "shelf_moderate": "1–2 days — trim minor surface spots (estimate)",
    },
    "Cabbage": {
        "ideal_storage": "Keep whole head tightly wrapped in the refrigerator crisper drawer.",
        "temp": "0–4°C (32–39°F).",
        "extra_tip": "Remove only bruised outer leaves as needed.",
        "preservation": "Shred for fermentation (sauerkraut) or blanch and freeze for soups.",
        "shelf_fresh": "2–4 weeks refrigerated (estimate)",
        "shelf_moderate": "3–5 days — peel outer leaves & inspect core (estimate)",
    },
    "Lettuce": {
        "ideal_storage": "Store in a vented container lined with dry paper towels in the crisper drawer.",
        "temp": "0–4°C (32–39°F).",
        "extra_tip": "Spin or pat leaves completely dry before storing to prevent sliminess.",
        "preservation": "Revive slightly wilted leaves in ice water for 10 minutes before serving.",
        "shelf_fresh": "5–10 days refrigerated (estimate)",
        "shelf_moderate": "1–2 days — discard slimy or pink-edged leaves (estimate)",
    },
    "Spinach": {
        "ideal_storage": "Keep dry and unwashed in a breathable box lined with paper towels.",
        "temp": "0–4°C (32–39°F).",
        "extra_tip": "Swap out wet paper towels every couple of days.",
        "preservation": "Blanch briefly, squeeze out water, and freeze in portions for curries/smoothies.",
        "shelf_fresh": "4–7 days refrigerated (estimate)",
        "shelf_moderate": "Use today in cooked dishes after removing wilted leaves (estimate)",
    },
    "Kale": {
        "ideal_storage": "Wrap unwashed leaves loosely in a damp paper towel inside an unsealed bag.",
        "temp": "0–4°C (32–39°F).",
        "extra_tip": "Keep away from ethylene-producing fruit to delay yellowing.",
        "preservation": "De-stem, blanch for 2 minutes, and freeze flat.",
        "shelf_fresh": "5–10 days refrigerated (estimate)",
        "shelf_moderate": "1–2 days — best sautéed or blended (estimate)",
    },
    "Corn": {
        "ideal_storage": "Keep ears inside their husks in the refrigerator until ready to cook.",
        "temp": "0–2°C (32–36°F).",
        "extra_tip": "Sweet corn loses sugar rapidly when stored warm.",
        "preservation": "Blanch ears 3–4 minutes, cool, slice off kernels, and freeze.",
        "shelf_fresh": "2–4 days refrigerated (estimate)",
        "shelf_moderate": "Use within 24 hours — cook thoroughly (estimate)",
    },
    "Mushroom": {
        "ideal_storage": "Store unwashed in a breathable brown paper bag in the refrigerator—never sealed plastic.",
        "temp": "1–4°C (34–40°F).",
        "extra_tip": "Brush clean right before cooking; wet mushrooms become slimy quickly.",
        "preservation": "Sauté sliced mushrooms with a little oil, cool, and freeze.",
        "shelf_fresh": "4–7 days refrigerated (estimate)",
        "shelf_moderate": "1–2 days — discard any slimy or fishy-smelling caps (estimate)",
    },
    "Pumpkin": {
        "ideal_storage": "Keep whole pumpkin in a cool, dry area; refrigerate cut wedges wrapped tightly.",
        "temp": "10–15°C whole; 1–4°C cut.",
        "extra_tip": "Check stem base for softening or mold.",
        "preservation": "Roast, puree, and freeze in portions for soups and baking.",
        "shelf_fresh": "1–3 months whole; 4–5 days cut & chilled (estimate)",
        "shelf_moderate": "1–2 days for cut pieces after trimming (estimate)",
    },
    "Beetroot": {
        "ideal_storage": "Remove leafy greens (leaving 2–3 cm of stem) and refrigerate unwashed in a bag.",
        "temp": "0–4°C (32–39°F).",
        "extra_tip": "Store detached greens separately like spinach and use within 2–3 days.",
        "preservation": "Roast or boil until tender, peel, slice, and freeze or pickle.",
        "shelf_fresh": "2–4 weeks refrigerated (estimate)",
        "shelf_moderate": "3–5 days — trim dry outer skin (estimate)",
    },
    "Ginger": {
        "ideal_storage": "Keep unpeeled root dry in a resealable bag with excess air pressed out in the crisper.",
        "temp": "4–10°C (39–50°F).",
        "extra_tip": "Keep away from excess moisture to prevent white fuzzy mold.",
        "preservation": "Freeze whole unpeeled ginger and grate directly from frozen.",
        "shelf_fresh": "2–4 weeks refrigerated (estimate)",
        "shelf_moderate": "3–7 days — inspect cut ends carefully (estimate)",
    },
}

PRODUCE_OPTIONS = ["Auto-detect (AI)"] + sorted(
    k for k in PRODUCE_GUIDANCE.keys() if k != "General Produce"
)


def _match_guidance_key(produce_name: str) -> str:
    """Resolve a produce name (exact or fuzzy) to a guidance dictionary key."""
    if not produce_name:
        return "General Produce"
    if produce_name in PRODUCE_GUIDANCE:
        return produce_name
    low = produce_name.lower()
    for key in PRODUCE_GUIDANCE:
        if key != "General Produce" and (key.lower() in low or low in key.lower()):
            return key
    return "General Produce"


def get_storage_recommendations(
    classification: str,
    produce_name: str,
    is_demo: bool = False,
) -> Dict[str, object]:
    """Build storage guidance, preservation tips, and an estimated shelf life."""
    key = _match_guidance_key(produce_name)
    info = PRODUCE_GUIDANCE[key]
    display_name = produce_name if produce_name and produce_name != "General Produce" else key
    label_prefix = "demo estimate" if is_demo else "AI visual analysis"

    if classification == "Fresh":
        summary = (
            f"Based on {label_prefix}, this {display_name.lower()} appears visually fresh. "
            "Store it under the recommended conditions below to maintain firmness, color, and flavor."
        )
        storage_tips: List[str] = [
            f"Storage setup: {info['ideal_storage']}",
            f"Recommended temperature: {info['temp']}",
            info["extra_tip"],
            "Check items every 2–3 days and place older produce at the front for first use.",
        ]
        preservation_tips: List[str] = [
            info["preservation"],
            "Avoid storing ethylene producers (apples, bananas, tomatoes) tightly beside leafy greens.",
            "Keep containers dry and clean to extend visual freshness.",
        ]
        shelf_life = info["shelf_fresh"]
    elif classification == "Moderate":
        summary = (
            f"Based on {label_prefix}, this {display_name.lower()} shows signs of aging, ripeness, "
            "or mild visible blemishes. Plan to consume it soon after inspecting it closely."
        )
        storage_tips = [
            "Inspect carefully for soft spots, bruises, or off odors; trim minor blemishes if the rest is firm.",
            "Use preferentially in cooked meals, soups, stir-fries, smoothies, or sauces.",
            f"Short-term storage: {info['ideal_storage']}",
            info["extra_tip"],
        ]
        preservation_tips = [
            info["preservation"],
            "Freeze or cook surplus portions today if you cannot consume the item within 1–2 days.",
        ]
        shelf_life = info["shelf_moderate"]
    else:  # Visibly Spoiled
        summary = (
            f"Based on {label_prefix}, significant dark spots, discoloration, decay, or mold-like cues "
            f"were detected on this {display_name.lower()}. Do not consume spoiled produce — verify by "
            "sight, smell, and texture, and discard if unsafe."
        )
        storage_tips = [
            "Isolate this item immediately from fresh produce so moisture and mold spores do not spread.",
            "Do not taste produce showing fuzz/mold, sliminess, leaking liquid, or sour/fermented odors.",
            "Wash and thoroughly dry the shelf, container, or crisper drawer before storing healthy food.",
        ]
        preservation_tips = [
            "Not recommended for preservation or freezing once visible spoilage is present.",
            "Compost uncontaminated plant scraps where local composting guidelines allow.",
        ]
        shelf_life = "Consume not recommended — discard if spoilage is confirmed (estimate)"

    return {
        "summary": summary,
        "tips": storage_tips,
        "preservation_tips": preservation_tips,
        "shelf_life_estimate": shelf_life,
        "produce_key": key,
        "target_temp": info["temp"],
    }
