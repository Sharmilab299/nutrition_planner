# Author: Sharmila B

import pandas as pd
import random
import uuid

# Load and preprocess the dataset
def load_data():
    data = pd.read_csv('food_data.csv')
    # Initialize a list to store valid rows
    valid_rows = []
    
    for index, row in data.iterrows():
        # Extract the caloric value and remove " cal"
        cal_value = row['Cals_per100grams'].replace(' cal', '')
        # Check if the cleaned value is a valid number
        try:
            float(cal_value)
            valid_rows.append(row)
        except ValueError:
            # Skip rows with invalid values like "100g"
            continue
    
    # Create a new DataFrame with valid rows
    cleaned_data = pd.DataFrame(valid_rows, columns=data.columns)
    # Convert Cals_per100grams to float after removing " cal"
    cleaned_data['Cals_per100grams'] = cleaned_data['Cals_per100grams'].str.replace(' cal', '').astype(float)
    return cleaned_data

# Filter vegetarian foods
def filter_vegetarian(data):
    non_veg_categories = [
        'Beef&Veal', 'ColdCuts&LunchMeat', 'Meat', 'Offal&Giblets', 'Pork',
        'Poultry&Fowl', 'Sausage', 'Venison&Game', 'Fish&Seafood'
    ]
    return data[~data['FoodCategory'].isin(non_veg_categories)]

# Filter beverage categories
def filter_beverages(data, drink_choice, alcohol_choice, beverage_type):
    if not drink_choice:
        return pd.DataFrame()  # No beverages
    if alcohol_choice:
        if beverage_type == 1:
            return data[data['FoodCategory'] == 'AlcoholicDrinks&Beverages']
        elif beverage_type == 2:
            return data[data['FoodCategory'] == 'Beer']
        elif beverage_type == 3:
            return data[data['FoodCategory'] == 'Wine']
    else:
        if beverage_type == 1:
            return data[data['FoodCategory'] == 'Non-AlcoholicDrinks&Beverages']
        elif beverage_type == 2:
            return data[data['FoodCategory'] == 'Soda&SoftDrinks']
    return pd.DataFrame()

# Generate a meal option
def generate_meal(data, target_calories, meal_type, veg):
    # Define meal categories based on meal type
    breakfast_categories = ['Fruits', 'Vegetables', 'Milk&DairyProducts', 'Yogurt', 'CerealProducts', 'Pastries,Breads&Rolls']
    lunch_categories = ['Vegetables', 'Legumes', 'Pasta&Noodles', 'Dishes&Meals', 'Soups']
    dinner_categories = ['Vegetables', 'Legumes', 'Dishes&Meals', 'Soups', 'Fish&Seafood']
    
    if veg == 1:  # Non-vegetarian
        lunch_categories.extend(['Beef&Veal', 'Poultry&Fowl', 'Fish&Seafood'])
        dinner_categories.extend(['Beef&Veal', 'Poultry&Fowl'])

    if meal_type == 'Breakfast':
        categories = breakfast_categories
    elif meal_type == 'Lunch':
        categories = lunch_categories
    else:  # Dinner
        categories = dinner_categories

    # Filter data for selected categories
    meal_data = data[data['FoodCategory'].isin(categories)]
    if meal_data.empty:
        return {"items": [], "total_calories": 0}

    # Randomly select 2-3 items
    num_items = random.randint(2, 3)
    selected_items = meal_data.sample(min(num_items, len(meal_data)))
    
    # Adjust portions to meet target calories
    items = []
    total_calories = 0
    remaining_calories = target_calories
    
    for _, row in selected_items.iterrows():
        # Assume 100g portions initially, adjust later
        cals_per_100g = row['Cals_per100grams']
        grams = min(remaining_calories / (cals_per_100g / 100), 200)  # Cap at 200g per item
        if grams > 0:  # Only include items with non-zero portions
            item_calories = (cals_per_100g / 100) * grams
            items.append({
                'FoodItem': row['FoodItem'],
                'Grams': round(grams, 1),
                'Calories': round(item_calories, 1)
            })
            total_calories += item_calories
            remaining_calories -= item_calories

    return {"items": items, "total_calories": round(total_calories, 1)}

# Generate a beverage option
def generate_beverage(beverage_data, target_calories):
    if beverage_data.empty:
        return {"items": [], "total_calories": 0}
    
    # Select one beverage
    beverage = beverage_data.sample(1).iloc[0]
    cals_per_100g = beverage['Cals_per100grams']
    # Assume beverage portion is 100-300ml
    grams = min(target_calories / (cals_per_100g / 100), 300)
    if grams > 0:
        item_calories = (cals_per_100g / 100) * grams
        return {
            "items": [{"FoodItem": beverage['FoodItem'], "Grams": round(grams, 1), "Calories": round(item_calories, 1)}],
            "total_calories": round(item_calories, 1)
        }
    return {"items": [], "total_calories": 0}

# Main function to generate meal plan
def generate_meal_plan(total_calories, veg, drink_choice, alcohol_choice, beverage_type):
    data = load_data()
    
    # Filter vegetarian if needed
    if veg == 0:
        data = filter_vegetarian(data)
    
    # Filter beverages
    beverage_data = filter_beverages(data, drink_choice, alcohol_choice, beverage_type)
    
    # Allocate calories: 30% Breakfast, 40% Lunch, 30% Dinner
    beverage_calories = total_calories * 0.1 if drink_choice else 0
    meal_calories = total_calories - beverage_calories
    breakfast_calories = meal_calories * 0.3
    lunch_calories = meal_calories * 0.4
    dinner_calories = meal_calories * 0.3
    
    # Generate beverage option (same for all meals)
    beverage_plan = generate_beverage(beverage_data, beverage_calories)
    
    # Generate meal plans
    meal_plan = {
        'Breakfast': [],
        'Lunch': [],
        'Dinner': [],
        'Beverage': beverage_plan
    }
    
    # Generate 3 options per meal
    for _ in range(3):
        breakfast = generate_meal(data, breakfast_calories, 'Breakfast', veg)
        lunch = generate_meal(data, lunch_calories, 'Lunch', veg)
        dinner = generate_meal(data, dinner_calories, 'Dinner', veg)
        meal_plan['Breakfast'].append(breakfast)
        meal_plan['Lunch'].append(lunch)
        meal_plan['Dinner'].append(dinner)
    
    return meal_plan

# Display meal plan
def display_meal_plan(meal_plan):
    print("\n=== Personalized Meal Plan for Today ===")
    for meal_type in ['Breakfast', 'Lunch', 'Dinner']:
        print(f"\n{meal_type}:")
        for i, option in enumerate(meal_plan[meal_type], 1):
            print(f"Option {i} (Total Calories: {option['total_calories']} kcal):")
            for item in option['items']:
                print(f"  - {item['FoodItem']}: {item['Grams']}g ({item['Calories']} kcal)")
    
    if meal_plan['Beverage']['items']:
        print("\nBeverage (Total Calories: {} kcal):".format(meal_plan['Beverage']['total_calories']))
        for item in meal_plan['Beverage']['items']:
            print(f"  - {item['FoodItem']}: {item['Grams']}ml ({item['Calories']} kcal)")

# User input and execution
def main():
    try:
        total_calories = float(input("Enter total daily calorie intake (kcal): "))
        veg = int(input("Vegetarian (0) or Non-Vegetarian (1): "))
        if veg not in [0, 1]:
            raise ValueError("Invalid vegetarian choice.")
        
        drink_choice = input("Include drinks? (Yes/No): ").lower() == 'yes'
        alcohol_choice = False
        beverage_type = 0
        
        if drink_choice:
            alcohol_choice = input("Include alcohol? (Yes/No): ").lower() == 'yes'
            if alcohol_choice:
                print("Select beverage type:")
                print("1. Alcoholic Drinks & Beverages")
                print("2. Beer")
                print("3. Wine")
                beverage_type = int(input("Enter choice (1-3): "))
                if beverage_type not in [1, 2, 3]:
                    raise ValueError("Invalid beverage type.")
            else:
                print("Select beverage type:")
                print("1. Non-Alcoholic Drinks & Beverages")
                print("2. Soda & Soft Drinks")
                beverage_type = int(input("Enter choice (1-2): "))
                if beverage_type not in [1, 2]:
                    raise ValueError("Invalid beverage type.")
        
        # Generate and display meal plan
        meal_plan = generate_meal_plan(total_calories, veg, drink_choice, alcohol_choice, beverage_type)
        display_meal_plan(meal_plan)
    
    except ValueError as e:
        print(f"Error: {e}")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")

if __name__ == "__main__":
    main()