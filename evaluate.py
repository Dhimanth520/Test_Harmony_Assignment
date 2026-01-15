import json
import sys

def load_json(filename):
    try:
        with open(filename, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"Error: {filename} not found.")
        return None

def compare_values(val1, val2):
    # Handling null
    if val1 is None and val2 is None:
        return True
    if val1 is None or val2 is None:
        return False
    
    # Handling floats 
    if isinstance(val1, (int, float)) and isinstance(val2, (int, float)):
        return round(float(val1), 2) == round(float(val2), 2)
    
    # Handling strings 
    if isinstance(val1, str) and isinstance(val2, str):
        return val1.strip().lower() == val2.strip().lower()
    
    # Handling booleans
    if isinstance(val1, bool) and isinstance(val2, bool):
        return val1 == val2
    
    return val1 == val2

def evaluate(detailed=False):
    outputs = load_json('output.json')
    ground_truth = load_json('ground_truth.json')

    if not outputs or not ground_truth:
        return

    # Create a dictionary for quick lookup by ID
    gt_dict = {item['id']: item for item in ground_truth}
    
    total_emails = len(outputs)
    
    # Fields to be checked
    fields_to_check = [
        'product_line', 'origin_port_code', 'origin_port_name',
        'destination_port_code', 'destination_port_name',
        'incoterm', 'cargo_weight_kg', 'cargo_cbm', 'is_dangerous'
    ]
    
    # Tracking per-field accuracy
    field_stats = {field: {'correct': 0, 'total': 0, 'errors': []} for field in fields_to_check}
    total_correct = 0
    total_fields = 0

    print(f"\n{'='*80}")
    print(f"EVALUATION RESULTS ({total_emails} Emails)")
    print(f"{'='*80}\n")

    for out in outputs:
        email_id = out.get('id')
        if email_id not in gt_dict:
            continue
            
        gt = gt_dict[email_id]
        
        for field in fields_to_check:
            field_stats[field]['total'] += 1
            total_fields += 1
            
            out_val = out.get(field)
            gt_val = gt.get(field)
            
            if compare_values(out_val, gt_val):
                field_stats[field]['correct'] += 1
                total_correct += 1
            else:
                field_stats[field]['errors'].append({
                    'id': email_id,
                    'expected': gt_val,
                    'got': out_val
                })

    # Calculating overall accuracy
    overall_accuracy = (total_correct / total_fields) * 100 if total_fields > 0 else 0
    
    print("PER-FIELD ACCURACY:")
    print("-" * 80)
    for field in fields_to_check:
        correct = field_stats[field]['correct']
        total = field_stats[field]['total']
        accuracy = (correct / total) * 100 if total > 0 else 0
        print(f"{field:25s}: {correct:2d}/{total:2d} = {accuracy:5.1f}%")
    
    print("-" * 80)
    print(f"\n  OVERALL ACCURACY: {total_correct}/{total_fields} = {overall_accuracy:.2f}%")
    print(f"\n{'='*80}\n")
    
if __name__ == "__main__":
    evaluate(detailed='--detailed' in sys.argv)



