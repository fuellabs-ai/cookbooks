"""Run public CPU weights against numeric edits, identical text and all examples."""
from pathlib import Path
from sentence_transformers import SentenceTransformer
import what_changed as recipe

model = SentenceTransformer(recipe.MODEL_ID, revision=recipe.MODEL_REVISION,
                            trust_remote_code=True, device="cpu")
root = Path(__file__).resolve().parent
same = 'Membership costs $40 per month.'
pairs = recipe.compare(same, same, model, recipe.DEFAULT_THRESHOLD, recipe.DEFAULT_FLOOR)
assert not any(p.label in ('changed', 'added', 'removed') for p in pairs), pairs
pairs = recipe.compare(same, 'Membership costs $50 per month.', model,
                       recipe.DEFAULT_THRESHOLD, recipe.DEFAULT_FLOOR)
assert any(p.label == 'changed' and '$40' in p.old and '$50' in p.new for p in pairs), pairs
print('PASS: unchanged text and a visitor-authored price edit')
for name in ('gtm_pricing_page', 'ecommerce_supplier_spec', 'npd_product_brief', 'sales_proposal_v7'):
    folder = root / 'examples' / name
    pairs = recipe.compare((folder/'old.txt').read_text(), (folder/'new.txt').read_text(),
                           model, recipe.DEFAULT_THRESHOLD, recipe.DEFAULT_FLOOR)
    assert any(p.label in ('changed', 'added', 'removed') for p in pairs), name
    assert all(p.old or p.new for p in pairs), name
    print(f'PASS: {name}: ' + ', '.join(f'{k}={sum(p.label == k for p in pairs)}' for k in ('changed','added','removed','reworded')))
print('PASS: public HobbyLM-Embed CPU recipe; no language model')
