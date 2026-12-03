# Lesson 3: A product "recipe" config file

> **Design lesson: configuration vs code.**
> The *engine* is generic; the *study* is data. To model a new product, change a file, not the code.

## 🌱 The LCA idea: bill of materials

A product is made of materials. Its **bill of materials (BoM)** lists them with their masses. A first-pass footprint is the sum of each material's footprint:

```
footprint(product) = Σ  mass(material) × factor(material)
```

Real LCA software (openLCA, SimaPro, Brightway…) works the same way at heart: a **generic calculation engine** and a **database of factors**, fed by a **model of the product** that the analyst writes as data.

## 🧱 The coding idea

Hard-coding a product like this…

```python
# 😬 To model a bicycle you must edit Python code
tshirt = [("textiles", 0.18), ("plastic_film", 0.01)]
```

…means every new product needs a programmer. Instead, describe products in **JSON** files in [`data/products/`](../../data/products):

```json
{
  "name": "T-shirt",
  "functional_unit": "1 cotton-blend T-shirt, delivered to a UK shop",
  "materials": [
    {"type": "textiles", "kg": 0.18},
    {"type": "plastic_film", "kg": 0.01},
    {"type": "cardboard", "kg": 0.02}
  ],
  "transport": [ ... ]
}
```

`json.load()` turns that into ordinary Python dicts and lists:

```python
recipe["name"]                  # "T-shirt"
recipe["materials"][0]["type"]  # "textiles"
```

> Notice the recipes also contain `transport` and `use_phase`. This lesson's code simply ignores them; lesson 8 uses them. A good config format can grow without breaking older code.

## 🛠️ What to do

Complete the `TODO`s in `recipe.py`:

1. **`load_recipe(path)`**: open the file and return `json.load(handle)`. Nothing else: no maths here!
2. **`footprint_by_material(recipe, factors)`**: loop over `recipe["materials"]`, call `calculate_footprint` for each line, and build a dict `{material: kg CO2e}`. If a material appears twice, **add** the lines together (hint: `dict.get(key, 0.0)`).
3. **`total_footprint(breakdown)`**: one line, using `sum`.

```bash
cd lessons/03_recipe_config
pytest -v
python recipe.py ../../data/products/tshirt.json
python recipe.py ../../data/products/bicycle.json
python recipe.py ../../data/products/laptop.json
```

## 🧪 Now model your own product

Create `data/products/my_product.json` (a chair, a phone case, a backpack…), then:

```bash
python recipe.py ../../data/products/my_product.json
```

You just modelled a new product **without writing a single line of Python**. That's the point of this lesson.

## ✅ Checklist

- [ ] All tests pass.
- [ ] `load_recipe` does no maths; `footprint_by_material` does no file reading.
- [ ] You created and ran at least one product file of your own.

## 🤔 Think about it

1. Run the laptop. Which material dominates? Why might a 1.3 kg "electronics" item weigh so much more in CO2e than 0.3 kg of aluminium?
2. What is a **functional unit** and why does every recipe have one? Would "1 T-shirt" and "1 T-shirt worn 50 times" give the same comparison between two T-shirts?
3. Try `python recipe.py ../../data/products/broken/missing_kg.json`. What happens? Would a non-programmer understand that error? (Lesson 6 fixes it.)

## 💡 Stretch

- Add a `--top N` option that only prints the N biggest contributors.
- Accept several recipe files at once (`nargs="+"` in argparse) and print a comparison.

➡️ Next: **[Lesson 4: Split I/O from calculation](../04_separation_of_concerns/README.md)**
