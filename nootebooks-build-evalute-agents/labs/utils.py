"""
Fonctions utilitaires pour l'atelier Agent de gestion des événements du campus.

This module provides helper functions for:
- Conversion des fonctions Python en schémas d'outils
- Conversion des réponses d'agents en traces pour l'évaluation
"""

import inspect
import json
from typing import Any, Callable, Dict, List, get_type_hints, get_origin, get_args
from datetime import datetime


def function_to_tool_schema(func: Callable) -> Dict[str, Any]:
    """
    Convertit une fonction Python en schéma d'outil compatible avec Microsoft Agents Framework.
    
    Cette fonction extrait :
    - Le nom de la fonction
    - La docstring comme description
    - Les paramètres avec annotations de type et descriptions Field (avec Annotated)
    - Les paramètres obligatoires
    
    Args:
        func: Fonction Python à convertir
        
    Returns:
        Dictionnaire représentant le schéma de l'outil
        
    Example:
        >>> from typing import Annotated
        >>> from pydantic import Field
        >>> 
        >>> def register_for_event(
        ...     student_id: Annotated[str, Field(description="Student ID")],
        ...     event_id: Annotated[str, Field(description="Event ID")],
        ...     student_name: Annotated[str, Field(description="Student's full name")]
        ... ) -> str:
        ...     '''Register a student for a campus event.'''
        ...     return "Success"
        >>> 
        >>> schema = function_to_tool_schema(register_for_event)
    """
    # Obtenir la signature de la fonction
    sig = inspect.signature(func)
    
    # Obtenir la docstring de la fonction
    description = inspect.getdoc(func) or f"Execute {func.__name__}"
    
    # Obtenir les annotations de type (inclut Annotated)
    type_hints = get_type_hints(func, include_extras=True)
    
    properties = {}
    required = []
    
    for param_name, param in sig.parameters.items():
        if param_name == 'self':
            continue
            
        # Obtenir l'annotation de type
        param_type_hint = type_hints.get(param_name, Any)
        
        # Extraire le type de base et les métadonnées Field si Annotated est utilisé
        param_description = ""
        base_type = param_type_hint
        
        # Vérifier s'il s'agit d'un type Annotated
        origin = get_origin(param_type_hint)
        if origin is not None:
            args = get_args(param_type_hint)
            if args:
                base_type = args[0]
                # Rechercher Field dans les métadonnées
                for metadata in args[1:]:
                    if hasattr(metadata, 'description'):
                        param_description = metadata.description
                        break
        
        # Associer les types Python aux types du schéma JSON
        json_type = _python_type_to_json_type(base_type)
        
        param_schema = {"type": json_type}
        if param_description:
            param_schema["description"] = param_description
        
        properties[param_name] = param_schema
        
        # Vérifier si le paramètre est obligatoire (sans valeur par défaut)
        if param.default == inspect.Parameter.empty:
            required.append(param_name)
    
    # Construire le schéma de l'outil
    tool_schema = {
        "type": "function",
        "function": {
            "name": func.__name__,
            "description": description,
            "parameters": {
                "type": "object",
                "properties": properties,
                "required": required
            }
        }
    }
    
    return tool_schema


def _python_type_to_json_type(python_type: Any) -> str:
    """
    Associe les types Python aux types du schéma JSON.
    
    Args:
        python_type: Type Python à convertir
        
    Returns:
        Type JSON Schema correspondant sous forme de chaîne
    """
    type_mapping = {
        str: "string",
        int: "integer",
        float: "number",
        bool: "boolean",
        list: "array",
        dict: "object",
    }
    
    # Gérer les types de base
    if python_type in type_mapping:
        return type_mapping[python_type]
    
    # Gérer les types génériques
    origin = get_origin(python_type)
    if origin is list:
        return "array"
    elif origin is dict:
        return "object"
    
    # Utiliser string par défaut pour les types inconnus
    return "string"


def convert_agent_response_to_trace(response) -> List[Dict[str, Any]]:
    """
    Convertit une réponse AgentRunResponse de Microsoft Agent Framework en trace normalisée.
    
    Ce format est compatible avec TaskAdherenceEvaluator d'Azure AI Evaluation,
    qui utilise les traces pour vérifier si l'agent a suivi le processus attendu.
    
    Args:
        response: Objet AgentRunResponse ou dictionnaire issu de agent.run()
        
    Returns:
        Liste des entrées de trace, chacune représentant un message de la conversation
        
    Example:
        >>> response = await agent.run("Register me for AI Workshop")
        >>> trace = convert_agent_response_to_trace(response)
        >>> # Use trace with TaskAdherenceEvaluator
    """
    # Convertir l'objet en dictionnaire
    response_dict = response if isinstance(response, dict) else response.to_dict()
    
    trace = []
    created_at = response_dict.get("created_at")
    run_id = response_dict.get("response_id")
    
    for msg in response_dict.get("messages", []):
        role = msg.get("role", {}).get("value")
        content_list = []
        
        for content in msg.get("contents", []):
            ctype = content.get("type")
            
            if ctype == "function_call":
                # L'assistant a initié un appel d'outil
                content_list.append({
                    "type": "tool_call",
                    "tool_call_id": content.get("call_id"),
                    "name": content.get("name"),
                    "arguments": json.loads(content.get("arguments", "{}"))
                })
            
            elif ctype == "function_result":
                # L'outil a renvoyé un résultat
                content_list.append({
                    "type": "tool_result",
                    "tool_result": content.get("result")
                })
            
            elif ctype == "text":
                # Message normal de l'assistant
                content_list.append({
                    "type": "text",
                    "text": content.get("text")
                })
        
        # Construire l'entrée finale de la trace
        trace_entry = {
            "createdAt": created_at,
            "run_id": run_id,
            "role": role,
            "content": content_list
        }
        
        # Optionnel : ajouter tool_call_id aux messages d'outil
        if role == "tool" and content_list and "tool_call_id" not in trace_entry:
            first_content = content_list[0]
            # Essayer de relier le résultat de l'outil à son identifiant d'appel
            if msg.get("contents"):
                trace_entry["tool_call_id"] = msg["contents"][0].get("call_id")
        
        trace.append(trace_entry)
    
    return trace


def print_agent_response(response, show_details: bool = False):
    """
    Affiche joliment une réponse d'agent.
    
    Args:
        response: AgentRunResponse issu de agent.run()
        show_details: Si True, afficher tout l'historique des messages et les métadonnées
    """
    print("=" * 60)
    print("REPONSE DE L'AGENT")
    print("=" * 60)
    
    # Texte principal de la réponse
    if hasattr(response, 'text'):
        print(f"\n{response.text}\n")
    elif hasattr(response, 'content'):
        print(f"\n{response.content}\n")
    
    if show_details:
        print("\n" + "-" * 60)
        print("DETAILS")
        print("-" * 60)
        
        # Afficher les appels d'outils éventuels
        response_dict = response if isinstance(response, dict) else response.to_dict()
        
        tool_calls = []
        for msg in response_dict.get("messages", []):
            for content in msg.get("contents", []):
                if content.get("type") == "function_call":
                    tool_calls.append({
                        "name": content.get("name"),
                        "arguments": json.loads(content.get("arguments", "{}"))
                    })
        
        if tool_calls:
            print(f"\n🔧 Appels d'outils effectués : {len(tool_calls)}")
            for i, tc in enumerate(tool_calls, 1):
                print(f"  {i}. {tc['name']}()")
                for key, value in tc['arguments'].items():
                    print(f"     - {key}: {value}")
        else:
            print("\n🔧 Appels d'outils effectués : Aucun")
    
    print("=" * 60)


# Exporter toutes les fonctions publiques
__all__ = [
    'function_to_tool_schema',
    'convert_agent_response_to_trace',
    'print_agent_response'
]
