"""Data schema definitions and validation rules for actual dataset."""

ACTUAL_COLUMNS = [
    "url",
    "address",
    "name",
    "online_order",
    "book_table",
    "rate",
    "votes",
    "phone",
    "location",
    "rest_type",
    "dish_liked",
    "cuisines",
    "approx_cost(for two people)",
    "reviews_list",
    "menu_item",
    "listed_in(type)",
    "listed_in(city)",
]

# Critical fields in the MAPPED (target) schema
CRITICAL_REQUIRED = [
    "restaurant_name",
    "city",
    "votes",
]

# Optional fields in MAPPED schema
OPTIONAL_WITH_DEFAULTS = [
    "locality",
    "address",
    "cuisines",
    "avg_cost_for_two",
    "aggregate_rating",
    "has_table_booking",
    "has_online_delivery",
    "rest_type",
    "dish_liked",
    "url",
]

CITY_ALIASES = {
    "bangalore": "Bangalore",
    "bengaluru": "Bangalore",
    "delhi": "New Delhi",
    "new delhi": "New Delhi",
    "mumbai": "Mumbai",
    "bombay": "Mumbai",
    "chennai": "Chennai",
    "madras": "Chennai",
    "kolkata": "Kolkata",
    "calcutta": "Kolkata",
    "hyderabad": "Hyderabad",
    "pune": "Pune",
    "ahmedabad": "Ahmedabad",
    "jaipur": "Jaipur",
    "surat": "Surat",
    "lucknow": "Lucknow",
    "kanpur": "Kanpur",
    "nagpur": "Nagpur",
    "indore": "Indore",
    "thane": "Thane",
    "bhopal": "Bhopal",
    "visakhapatnam": "Visakhapatnam",
    "pimpri-chinchwad": "Pimpri-Chinchwad",
    "patna": "Patna",
    "vadodara": "Vadodara",
    "ghaziabad": "Ghaziabad",
    "ludhiana": "Ludhiana",
    "agra": "Agra",
    "nashik": "Nashik",
    "faridabad": "Faridabad",
    "meerut": "Meerut",
    "rajkot": "Rajkot",
    "kalyan-dombivli": "Kalyan-Dombivli",
    "vasai-virar": "Vasai-Virar",
    "varanasi": "Varanasi",
    "srinagar": "Srinagar",
    "aurangabad": "Aurangabad",
    "dhanbad": "Dhanbad",
    "amritsar": "Amritsar",
    "navi mumbai": "Navi Mumbai",
    "allahabad": "Prayagraj",
    "prayagraj": "Prayagraj",
    "ranchi": "Ranchi",
    "howrah": "Howrah",
    "coimbatore": "Coimbatore",
    "jabalpur": "Jabalpur",
    "gwalior": "Gwalior",
    "vijayawada": "Vijayawada",
    "jodhpur": "Jodhpur",
    "madurai": "Madurai",
    "raipur": "Raipur",
    "kota": "Kota",
    "guwahati": "Guwahati",
    "chandigarh": "Chandigarh",
    "solapur": "Solapur",
    "hubballi-dharwad": "Hubballi-Dharwad",
    "mysuru": "Mysuru",
    "tiruchirappalli": "Tiruchirappalli",
    "bareilly": "Bareilly",
    "aligarh": "Aligarh",
    "tiruppur": "Tiruppur",
    "moradabad": "Moradabad",
    "jalandhar": "Jalandhar",
    "bhubaneswar": "Bhubaneswar",
    "salem": "Salem",
    "warangal": "Warangal",
    "guntur": "Guntur",
    "bhiwandi": "Bhiwandi",
    "saharanpur": "Saharanpur",
    "gorakhpur": "Gorakhpur",
    "bikaner": "Bikaner",
    "amravati": "Amravati",
    "noida": "Noida",
    "jamshedpur": "Jamshedpur",
    "bhilai": "Bhilai",
    "cuttack": "Cuttack",
    "firozabad": "Firozabad",
    "kochi": "Kochi",
    "kozhikode": "Kozhikode",
    "thiruvananthapuram": "Thiruvananthapuram",
    "malappuram": "Malappuram",
    "durgapur": "Durgapur",
    "asansol": "Asansol",
    "dehradun": "Dehradun",
    "ajmer": "Ajmer",
    "jamnagar": "Jamnagar",
    "ullal": "Ullal",
    "nanded-waghala": "Nanded-Waghala",
    "kolhapur": "Kolhapur",
    "akola": "Akola",
    "gulbarga": "Gulbarga",
    "muzaffarnagar": "Muzaffarnagar",
    "latur": "Latur",
    "sangli": "Sangli",
    "rohtak": "Rohtak",
    "korba": "Korba",
    "bhavnagar": "Bhavnagar",
    "kakinada": "Kakinada",
    "bhagalpur": "Bhagalpur",
    "panipat": "Panipat",
    "durg-bhilai nagar": "Durg-Bhilai Nagar",
    "tirunelveli": "Tirunelveli",
    "ujjain": "Ujjain",
    "sagar": "Sagar",
    "tuticorin": "Tuticorin",
    "belgaum": "Belgaum",
    "nizamabad": "Nizamabad",
    "parbhani": "Parbhani",
    "tumkur": "Tumkur",
    "bidar": "Bidar",
    "nadiad": "Nadiad",
    "hospet": "Hospet",
    "shimoga": "Shimoga",
    "hubli-dharwad": "Hubli-Dharwad",
    "karnal": "Karnal",
    "ulhasnagar": "Ulhasnagar",
    "jhansi": "Jhansi",
    "mirzapur": "Mirzapur",
    "raichur": "Raichur",
    "ramanathapuram": "Ramanathapuram",
    "satara": "Satara",
    "dhule": "Dhule",
    "anantapur": "Anantapur",
    "hosur": "Hosur",
    "jalgaon": "Jalgaon",
    "khurda": "Khurda",
    "kurnool": "Kurnool",
    "pali": "Pali",
    "satna": "Satna",
    "ambattur": "Ambattur",
    "rourkela": "Rourkela",
    "bokaro": "Bokaro",
    "panchkula": "Panchkula",
    "gandhinagar": "Gandhinagar",
    "baranagar": "Baranagar",
    "mathura": "Mathura",
    "siliguri": "Siliguri",
    "avadi": "Avadi",
    "ambala": "Ambala",
    "fazilka": "Fazilka",
    "shimla": "Shimla",
    "bhatinda": "Bhatinda",
    "moga": "Moga",
    "pathankot": "Pathankot",
    "jammu": "Jammu",
    "udhampur": "Udhampur",
    "kathua": "Kathua",
    "anantnag": "Anantnag",
    "leh": "Leh",
    "kargil": "Kargil",
    "port blair": "Port Blair",
    "kavaratti": "Kavaratti",
    "daman": "Daman",
    "silvassa": "Silvassa",
}

TARGET_COLUMNS = [
    "restaurant_id",
    "restaurant_name",
    "city",
    "locality",
    "address",
    "cuisines",
    "avg_cost_for_two",
    "aggregate_rating",
    "votes",
    "has_table_booking",
    "has_online_delivery",
    "rest_type",
    "dish_liked",
    "url",
]


def clean_city(city: str) -> str:
    """Normalize city name to standard format."""
    if not isinstance(city, str):
        return ""
    city = city.strip().lower()
    return CITY_ALIASES.get(city, city.title())


def clean_price(price) -> float:
    """Convert price to float, handling various formats."""
    if price is None:
        return 0.0
    if isinstance(price, (int, float)):
        return float(price)
    if isinstance(price, str):
        price = price.replace(",", "").replace("₹", "").replace("Rs", "").strip()
        try:
            return float(price)
        except ValueError:
            return 0.0
    return 0.0


def parse_rating(rate_str) -> float:
    """Parse rating from string like '4.1/5' to float 4.1."""
    if rate_str is None:
        return 0.0
    if isinstance(rate_str, (int, float)):
        return float(rate_str)
    if isinstance(rate_str, str):
        rate_str = rate_str.strip()
        if "/" in rate_str:
            try:
                return float(rate_str.split("/")[0])
            except (ValueError, IndexError):
                return 0.0
        try:
            return float(rate_str)
        except ValueError:
            return 0.0
    return 0.0


def validate_row(row: dict) -> bool:
    """Check if a row has all critical required fields with valid values."""
    for col in CRITICAL_REQUIRED:
        if col not in row or row[col] is None:
            return False
        if isinstance(row[col], str) and not row[col].strip():
            return False
    return True


def get_data_path() -> str:
    """Return the path to the processed parquet file."""
    return "data/processed/restaurants.parquet"
