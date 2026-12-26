from profile_loader import load_profile

import json

from jsonschema import validate, ValidationError


def execute_tool(tool_name, arguments):

    # 1. Check whether the tool is allowed
    if tool_name not in AVAILABLE_TOOLS:

        return {
            "status": "error",
            "message": "Tool is not allowed."
        }

    try:

        # 2. Convert JSON string to Python dictionary
        arguments = json.loads(arguments)

        # 3. Validate the tool arguments
        validate(
            instance=arguments,
            schema=TOOL_SCHEMAS[tool_name]
        )

        # 4. Retrieve the actual function
        function = AVAILABLE_TOOLS[tool_name]

        # 5. Execute the function
        result = function(**arguments)

        return result

    except (json.JSONDecodeError, ValidationError):

        return {
            "status": "error",
            "message": "Invalid tool arguments."
        }


def lookup_profile(field):

    profile = load_profile()

    field = field.strip().lower()

    if field in profile:

        return {
            "status": "success",
            "field": field,
            "data": profile[field]
        }

    return {
        "status": "not_found",
        "field": field,
        "message": "Information is not available."
    }


def request_notification(message):

    print("\n--- Notification Simulation ---")

    print("Notification Message:", message)

    return {
        "status": "simulated",
        "message": message
    }


TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "lookup_profile",

            "description": (
                "Retrieve professional information "
                "about the profile owner."
            ),

            "parameters": {
                "type": "object",

                "properties": {
                    "field": {
                        "type": "string",

                        "description": (
                            "The profile field to retrieve, "
                            "such as name, education, skills, "
                            "experience, projects, job_title, "
                            "or research_interests."
                        )
                    }
                },

                "required": ["field"],

                "additionalProperties": False
            }
        }
    }
]

AVAILABLE_TOOLS = {

    "lookup_profile": lookup_profile,

    "request_notification": request_notification
}

TOOLS.append(
    {
        "type": "function",
        "function": {
            "name": "request_notification",

            "description": (
                "Request a notification to the profile owner "
                "when the user explicitly asks to contact "
                "or notify the owner."
            ),

            "parameters": {

                "type": "object",

                "properties": {

                    "message": {

                        "type": "string",

                        "description": (
                            "The message that should be "
                            "sent to the profile owner."
                        ),

                        "minLength": 1,

                        "maxLength": 500
                    }
                },

                "required": ["message"],

                "additionalProperties": False
            }
        }
    }
)


# Add this missing dictionary
TOOL_SCHEMAS = {
    tool["function"]["name"]: tool["function"]["parameters"]
    for tool in TOOLS
}

if __name__ == "__main__":

    result = execute_tool(
        "request_notification",
        '{"message": "There is a new job opportunity."}'
    )

    print(result)