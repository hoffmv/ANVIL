"""
ANVIL Web Interface - Streamlit-based UI for code refinement
"""
from __future__ import annotations
import os
import sys
from pathlib import Path
import streamlit as st
from typing import List, Dict

from anvil.llm import LLM
from anvil.indexer import CodeIndex
from anvil.patcher import Patcher
from anvil.tools.registry import RepositoryAnalyzer
from anvil.settings import Settings

st.set_page_config(
    page_title="ANVIL - Local Code Refiner",
    page_icon="🔨",
    layout="wide"
)

def initialize_anvil(repo_path: str, settings: Settings):
    """Initialize ANVIL components"""
    provider = settings.get_provider()
    config = settings.get_provider_config(provider)
    
    try:
        llm = LLM(provider=provider, config=config)
    except Exception as e:
        st.error(f"Failed to initialize LLM: {e}")
        llm = LLM(provider="mock", config={})
    
    indexer = CodeIndex(repo_path)
    indexer.build()
    patcher = Patcher(repo_path)
    analyzer = RepositoryAnalyzer(repo_path)
    analyzer.detect_repo_capabilities()
    return llm, indexer, patcher, analyzer

def main():
    st.title("🔨 ANVIL - Local Code Refiner")
    st.markdown("*Hardens any codebase into a working product*")
    
    repo_path = os.getenv("REPL_HOME", ".")
    
    if "settings" not in st.session_state:
        st.session_state.settings = Settings()
    
    settings = st.session_state.settings
    
    if "initialized" not in st.session_state or st.session_state.get("settings_changed", False):
        with st.spinner("Initializing ANVIL..."):
            llm, indexer, patcher, analyzer = initialize_anvil(repo_path, settings)
            st.session_state.llm = llm
            st.session_state.indexer = indexer
            st.session_state.patcher = patcher
            st.session_state.analyzer = analyzer
            st.session_state.initialized = True
            st.session_state.settings_changed = False
    
    llm = st.session_state.llm
    indexer = st.session_state.indexer
    patcher = st.session_state.patcher
    analyzer = st.session_state.analyzer
    
    with st.sidebar.expander("⚙️ Settings", expanded=False):
        st.subheader("LLM Provider")
        
        provider = st.selectbox(
            "Select Provider",
            options=["local", "openai", "anthropic", "custom"],
            index=["local", "openai", "anthropic", "custom"].index(settings.get_provider()),
            help="Local: LM Studio | OpenAI/Anthropic: API-based"
        )
        
        provider_config = settings.get_provider_config(provider)
        
        if provider == "local":
            st.info("🏠 Local LLM via LM Studio")
            base_url = st.text_input("Base URL", value=provider_config.get("base_url", "http://localhost:1234/v1"))
            model = st.text_input("Model", value=provider_config.get("model", "gpt-oss-20b"))
            api_key = st.text_input("API Key", value=provider_config.get("api_key", "lm-studio"))
            
            if st.button("Save Local Settings"):
                settings.set_provider("local")
                settings.update_provider_config("local", {
                    "base_url": base_url,
                    "model": model,
                    "api_key": api_key
                })
                st.session_state.settings_changed = True
                st.success("Settings saved! Reinitializing...")
                st.rerun()
        
        elif provider == "openai":
            st.info("🌐 OpenAI API")
            api_key = st.text_input("API Key", type="password", value=provider_config.get("api_key", ""))
            model = st.selectbox(
                "Model",
                options=["gpt-4o", "gpt-4o-mini", "gpt-4-turbo", "gpt-3.5-turbo"],
                index=0 if provider_config.get("model", "gpt-4o-mini") not in ["gpt-4o", "gpt-4o-mini", "gpt-4-turbo", "gpt-3.5-turbo"] else ["gpt-4o", "gpt-4o-mini", "gpt-4-turbo", "gpt-3.5-turbo"].index(provider_config.get("model", "gpt-4o-mini"))
            )
            
            if st.button("Save OpenAI Settings"):
                if not api_key:
                    st.error("API Key is required for OpenAI")
                else:
                    settings.set_provider("openai")
                    settings.update_provider_config("openai", {
                        "api_key": api_key,
                        "model": model,
                        "base_url": "https://api.openai.com/v1"
                    })
                    st.session_state.settings_changed = True
                    st.success("Settings saved! Reinitializing...")
                    st.rerun()
        
        elif provider == "anthropic":
            st.info("🧠 Anthropic API")
            api_key = st.text_input("API Key", type="password", value=provider_config.get("api_key", ""))
            model = st.selectbox(
                "Model",
                options=["claude-3-5-sonnet-20241022", "claude-3-opus-20240229", "claude-3-sonnet-20240229", "claude-3-haiku-20240307"],
                index=0 if provider_config.get("model", "claude-3-5-sonnet-20241022") not in ["claude-3-5-sonnet-20241022", "claude-3-opus-20240229", "claude-3-sonnet-20240229", "claude-3-haiku-20240307"] else ["claude-3-5-sonnet-20241022", "claude-3-opus-20240229", "claude-3-sonnet-20240229", "claude-3-haiku-20240307"].index(provider_config.get("model", "claude-3-5-sonnet-20241022"))
            )
            
            if st.button("Save Anthropic Settings"):
                if not api_key:
                    st.error("API Key is required for Anthropic")
                else:
                    settings.set_provider("anthropic")
                    settings.update_provider_config("anthropic", {
                        "api_key": api_key,
                        "model": model
                    })
                    st.session_state.settings_changed = True
                    st.success("Settings saved! Reinitializing...")
                    st.rerun()
        
        elif provider == "custom":
            st.info("🔧 Custom OpenAI-compatible API")
            base_url = st.text_input("Base URL", value=provider_config.get("base_url", ""))
            model = st.text_input("Model", value=provider_config.get("model", ""))
            api_key = st.text_input("API Key", type="password", value=provider_config.get("api_key", ""))
            
            if st.button("Save Custom Settings"):
                if not base_url:
                    st.error("Base URL is required")
                else:
                    settings.set_provider("custom")
                    settings.update_provider_config("custom", {
                        "base_url": base_url,
                        "model": model,
                        "api_key": api_key or "custom"
                    })
                    st.session_state.settings_changed = True
                    st.success("Settings saved! Reinitializing...")
                    st.rerun()
    
    st.sidebar.markdown("---")
    st.sidebar.header("📋 Detected Capabilities")
    available_tools = analyzer.available_tools
    if available_tools:
        for lang, tools in sorted(available_tools.items()):
            tool_str = f" ({', '.join(sorted(tools))})" if tools else ""
            st.sidebar.markdown(f"✓ **{lang}**{tool_str}")
    else:
        st.sidebar.info("No languages detected")
    
    st.sidebar.markdown("---")
    current_provider = settings.get_provider()
    st.sidebar.markdown(f"**LLM Provider:** {current_provider.upper()}")
    st.sidebar.markdown(f"**Indexed chunks:** {len(indexer.store)}")
    
    tab1, tab2, tab3 = st.tabs(["💬 Chat", "🔍 Review", "📊 Status"])
    
    with tab1:
        st.header("Chat with your Codebase")
        
        if "messages" not in st.session_state:
            st.session_state.messages = []
        
        for msg in st.session_state.messages:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])
        
        if prompt := st.chat_input("Describe your objective (e.g., 'fix the bug in auth.py')"):
            st.session_state.messages.append({"role": "user", "content": prompt})
            with st.chat_message("user"):
                st.markdown(prompt)
            
            with st.chat_message("assistant"):
                with st.spinner("Analyzing..."):
                    context_results = indexer.search(prompt, top_k=8)
                    context = "\n\n".join([r["text"] for r in context_results])
                    
                    analysis_prompt = f"""You are ANVIL, a code refining assistant.

User objective: {prompt}

Relevant code context:
{context}

Provide a concise analysis and suggest specific changes. If a patch is needed, describe it clearly."""
                    
                    response = llm.chat([{"role": "user", "content": analysis_prompt}])
                    st.markdown(response)
                    st.session_state.messages.append({"role": "assistant", "content": response})
    
    with tab2:
        st.header("🔍 Static Analysis & Review")
        
        if st.button("Run Code Review", type="primary"):
            with st.spinner("Running static analysis..."):
                from anvil.tools.run_tools import run_many
                from anvil.tools.registry import LANGUAGE_REGISTRY
                
                review_results = []
                caps = analyzer.available_tools
                
                for lang_key, cap in LANGUAGE_REGISTRY.items():
                    if lang_key in caps:
                        tools = caps[lang_key]
                        
                        for lint_cmd in cap.lint_commands:
                            tool_name = lint_cmd.split()[0]
                            if tool_name in tools or not tools:
                                results = run_many([lint_cmd], cwd=repo_path)
                                for r in results:
                                    review_results.append({
                                        "language": cap.language,
                                        "command": r.command,
                                        "success": r.success,
                                        "output": r.stdout + r.stderr
                                    })
                
                if review_results:
                    for result in review_results:
                        status = "✅" if result["success"] else "⚠️"
                        with st.expander(f"{status} {result['language']}: {result['command']}"):
                            st.code(result["output"], language="text")
                else:
                    st.info("No linters available for detected languages")
                
                context_results = indexer.search("code quality issues bugs errors", top_k=10)
                context = "\n\n".join([r["text"] for r in context_results])
                
                review_prompt = f"""You are ANVIL, a code review assistant.

Analyze this codebase for:
- Code quality issues
- Potential bugs
- Security concerns
- Best practice violations

Relevant code:
{context}

Provide a structured review with specific recommendations."""
                
                with st.spinner("AI code review in progress..."):
                    ai_review = llm.chat([{"role": "user", "content": review_prompt}])
                    st.markdown("### 🤖 AI Code Review")
                    st.markdown(ai_review)
    
    with tab3:
        st.header("📊 System Status")
        
        col1, col2 = st.columns(2)
        
        caps = analyzer.available_tools
        
        with col1:
            st.metric("Languages Detected", len(caps))
            st.metric("Indexed Chunks", len(indexer.store))
            st.metric("LLM Mode", os.getenv("ANVIL_LLM_MODE", "mock").upper())
        
        with col2:
            st.metric("Repository", Path(repo_path).name)
            if caps:
                total_tools = sum(len(tools) for tools in caps.values())
                st.metric("Available Tools", total_tools)
        
        st.markdown("### 🛠️ Capabilities Detail")
        if caps:
            for lang, tools in sorted(caps.items()):
                st.markdown(f"**{lang}:** {', '.join(sorted(tools)) if tools else 'detected'}")

if __name__ == "__main__":
    main()
