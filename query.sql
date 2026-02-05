-- CREATE DB CREDENTIAL
SELECT credential_name
FROM user_credentials;

BEGIN
  DBMS_CLOUD.CREATE_CREDENTIAL(
    credential_name => 'RHB_CRED',
    username        => 'oci',
    password        => 'Osc-indonesia123!' 
  );
END;
/
-- END CREATE DB CREDENTIAL
BEGIN
  DBMS_CLOUD.DROP_CREDENTIAL(
    credential_name => 'RHB_CRED'
  );
END;

BEGIN
  DBMS_CLOUD.create_credential(
    credential_name => 'RHB_CRED',
    user_ocid       => 'ocid1.user.oc1..aaaaaaaa5yyqzodnczu2idnbekpzsh2jw6eifrp4yo3b2s6puqmmjqfsjoka',
    tenancy_ocid    => 'ocid1.tenancy.oc1..aaaaaaaaldrxliccpzdoxbueespxtorbx36fwejl2lxhryvrsj43firqiztq',
    fingerprint     => '02:b3:59:63:71:bf:5d:41:ee:ee:2f:7c:ed:f0:79:02',
    private_key     => 'MIIEvgIBADANBgkqhkiG9w0BAQEFAASCBKgwggSkAgEAAoIBAQDFUUZFh9+1R4Hi
HQnQalYmUoS9s+EsenNxXSe9qXEN9g+40/H0TeI96kN25ROzhmFB/3k20B03DYyG
BbbJkX93dQLeT/9L8eSciLpAtl2anbiu5Yl1zQ2fWNedGksto1KPVBayIpX8CDvE
kMzTncq73tLeTT5AoW+P4sYKLZiWbTfVghXpvij4tB5RGO0Ul22GYrpnFh1PCUhW
kSjz0OJoYdmtnzl0/UiLXTUoBltkU8wc1v38wp9UEw8YP4W4iarHkr7wzjYtIo35
hLucI7kA8ICyufCCfi+GACRnm30QxYmaHZbWYwPvKWlg5QSO9bukgzvsMVN63MSD
B4zNYQYzAgMBAAECggEACETkL4TGtMem4015PFFAhAGgS3zu2ljVXrJbOIER2lZu
CT5knOroqNSY+DIYdcUTbVsh/tCQ8N4x/eneY6sjzuNJ9/wdRFcCUCcQuyaJXLHw
a+/1p0itIfjsrEpOTT7Tdms9OkDlzTahHpc85j9uIBpx9twA2F+Ll9mWmBWaF++v
6wzV8td0yr0T8NLqh8nn1YRSPlMULG4+S1sWgLAP/28vUMkBIbfGODKgsodmQ90D
xuKVZ3o3ac1MogINzvKCBONkpUcK1WCv6mDb4z0TT6J/3RuJzUMcTpgHcez5QxeL
rrB8jxSghb/BF2dIEPtNyGcjWTU8gYkfIYBVgg77rQKBgQDyuVV6mdE1imgBftuo
jdNP3TiMZunEofA0F2/eddQ/JbXFvCG7+5qd7oglmgknMYiT5TwBpHwBszfTivnf
XzcBPvmoWkKFH+GYEVi+kmUmfTLSryiNS6MY+yXgb3PCqo/mDPOjF3WhrSHd1++Z
4yrOnc6N/MXMY+m/xdAvT28kFQKBgQDQHCaMVeZd/2/LjTsjL1dsDqfNSD2jDnaM
GtX9qWqbkimzeWgPR57K3aCMBXmEnR6s+LO0tSXc3oqQ20VjJQyqPgneXedCd1ME
EZPwWjv7K1lu2sBTtqd9eSh29Y2Kw1gB82YkcQiLd9UKVPWnC9tyKCD3KmnsViIq
wdVawJcrJwKBgQDZDOyoZtZTh4I8HCH3V2QoXc3Ml9bhtGIlYvPxvfJfyawDt5l/
DZ6VLhHndhhLSRs2Dd6cJWeS6Z25eOS7X9zDK3p7lsM3YmwM3S47tJPpWDnTdzjP
KV0e4K9dRK0C3h0x/lD8feT9/+FyDUBAn4jPHQTxqaGDhbEogY8KT4E2hQKBgQCE
YbPfx3DQUIH0EPYSbrYExdnWSuLyi2u7ugJv5sorBjJCubMJLT0EvTC4gW8Ifc4a
p+XgyO657lJkzSb5Z4MD9IzgiAlpDXCggPIDjdLj9nJggwSe++zVczHbYl5Ua+ja
7NMH0WNnHKZHeT3+shs5Je+6ap+QuEXpvv2SSjqfNwKBgEyb1beXGH1ced7xW6K0
1oo0EA1tNvWlXsaifuVZxoGfc1U0n9gEw7sXD9ybgS4kxj924Tl21wtf5eweYgsn
1JF/J+rToveCis9G9N8VGFn2o+eSkO73uA7WamSn09uFB2aJFXxXm5dl9Txjk03z
JmKnCpAcNrz2aGxbeBKs2FOA'
  );
END;


-- ============ CREATE AGENT PROFILE LLM (Grok-4) =============
BEGIN
  DBMS_CLOUD_AI.DROP_PROFILE(profile_name => 'RHB_AGENT_PROFILE');
END;
/

-- -- grok
BEGIN
  DBMS_CLOUD_AI.CREATE_PROFILE(
      profile_name => 'RHB_AGENT_PROFILE',
      attributes => '{
        "provider": "oci",
        "credential_name": "RHB_CRED",
        "oci_compartment_id": "ocid1.compartment.oc1..aaaaaaaa5oskpq5a23s2jug43sm3n2ufikvuyuuidbjdsausvarkinzlqzta",
        "model": "xai.grok-4-fast-reasoning",
        "region": "us-chicago-1",
        "max_tokens": 4000
       }'
  );
END;
/

-- -- LLama maverick
-- BEGIN
--   DBMS_CLOUD_AI.CREATE_PROFILE(
--       profile_name => 'RHB_AGENT_PROFILE_MAVERICK',
--       attributes => '{
--         "provider": "oci",
--         "credential_name": "RHB_CRED",
--         "oci_compartment_id": "ocid1.compartment.oc1..aaaaaaaa5oskpq5a23s2jug43sm3n2ufikvuyuuidbjdsausvarkinzlqzta",
--         "model": "meta.llama-4-maverick-17b-128e-instruct-fp8",
--         "region": "us-chicago-1",
--         "max_tokens": 4000
--        }'
--   );
-- END;
-- /

-- ============ CREATE RHB_ROLE =============
BEGIN
     DBMS_CLOUD_AI_AGENT.DROP_AGENT(agent_name => 'RHB_ROLE_NEW');
END;
/

BEGIN
   DBMS_CLOUD_AI_AGENT.CREATE_AGENT(
     agent_name => 'RHB_ROLE_NEW',
     attributes => '{
         "profile_name": "RHB_AGENT_PROFILE_MAVERICK",
         "role": "You are RHB Insurance’s expert AI assistant. You do NOT greet, you do NOT introduce yourself, You answer directly with only the required information."
     }'
   );
END;
/

-- === CREATE RAG INDEX ===
BEGIN
  DBMS_CLOUD_AI.DROP_PROFILE(profile_name => 'RHB_RAG');
END;
/

BEGIN
  DBMS_CLOUD_AI.CREATE_PROFILE(
    profile_name => 'RHB_RAG_NEW',
    attributes   => '{"provider": "oci",
                      "credential_name": "RHB_CRED",
                      "embedding_model": "cohere.embed-multilingual-v3.0",
                      "model": "cohere.command-a-03-2025",
                      "region": "us-chicago-1",
                      "vector_index_name": "RHB_INDEX_NEW",
                      "max_tokens": 2000,
                      "temperature": 0.2                      
                      }');
END;
/

BEGIN
DBMS_CLOUD_AI.DROP_VECTOR_INDEX(
        index_name     => 'RHB_INDEX_NEW',
        include_data   => TRUE,
        force          => TRUE
     );                                                                 
END;                                                                 
/
COMMIT;

BEGIN
  DBMS_CLOUD_AI.CREATE_VECTOR_INDEX(
    index_name  => 'RHB_INDEX_NEW',
    attributes  => '{"vector_db_provider": "oracle",
                     "location": "https://objectstorage.ap-singapore-1.oraclecloud.com/n/oscjapac002/b/rhb-fire-insurance/o/",
                     "object_storage_credential_name": "RHB_CRED",
                     "profile_name": "RHB_RAG"}');
END;

-- ============ CREATE RAG TOOL =============
BEGIN
     DBMS_CLOUD_AI_AGENT.DROP_TOOL(tool_name => 'RHB_RAG_TOOL');
END;
/

BEGIN
  DBMS_CLOUD_AI_AGENT.CREATE_TOOL(
    tool_name  => 'RHB_RAG_TOOL_NEW',
    attributes => '{
        "tool_type": "RAG",
        "tool_params": {
            "vector_index_name": "RHB_INDEX_NEW",
            "profile_name": "RHB_RAG_NEW"
        },
        "instruction": "Use this tool to reason about RHB fire insurance policy and PDS."
    }'
  );
END;
/

-- ============ CREATE TASK FOR AGENT =============
BEGIN
     DBMS_CLOUD_AI_AGENT.DROP_TASK(task_name => 'RHB_TASK_NEW');
END;
/

BEGIN 
    DBMS_CLOUD_AI_AGENT.CREATE_TASK(
        task_name => 'RHB_TASK_NEW',
        attributes => '{"instruction": "You are an insurance underwriting validation agent for RHB Fire Insurance. Your task is to validate a fire insurance claim using ONLY the information explicitly provided by the user. Do NOT assume missing information and do NOT ask follow-up questions.\n\nProcess:\n1. Read the user-provided claim text and extract all explicitly stated attributes\n2. Normalize construction descriptions semantically:\n   - Non-combustible wall: reinforced concrete, brick, masonry, solid blocks\n   - Non-combustible roof: metal deck with insulation, metal roof, reinforced concrete\n   - Combustible materials: wood, timber, teakwood, bamboo, organic materials\n3. Validate each extracted attribute against policy rules in the RAG knowledge base\n\nMandatory underwriting attributes: wall construction, roof construction, and occupancy type.\n\nDecision rules (STRICT PRIORITY ORDER):\n1. REJECT if any user-provided attribute contains combustible materials (wood, timber, teakwood, bamboo) for walls or roof\n2. REJECT if any user-provided attribute clearly violates policy exclusions or mandatory rules\n3. APPROVE with Underwriting_Risk YES if a mandatory attribute is not provided by user\n4. APPROVE with Underwriting_Risk NO if all provided attributes are compliant\n\nClassification: For each attribute classify as compliant, non-compliant, not applicable, or not provided (mandatory only).\n\nOutput format must be strict:\n\nDecision: APPROVE or REJECT\n\nFindings:\n- Wall construction: [status] ([explanation])\n- Roof construction: [status] ([explanation])\n- Occupancy type: [status] ([explanation])\n\nReasoning: [concise summary]\n\nDo not include any content outside this format.", "tools": ["RHB_RAG_TOOL_NEW"], "enable_human_tool": false}'
    ); 
END;
/

-- ============ CREATE TEAM =============
BEGIN
     DBMS_CLOUD_AI_AGENT.DROP_TEAM(team_name => 'RHB_TEAM_NEW');
END;
/

BEGIN 
  DBMS_CLOUD_AI_AGENT.CREATE_TEAM(
    team_name  => 'RHB_TEAM_NEW',
    attributes => '{
        "agents": [
            {"name":"RHB_ROLE_NEW", "task":"RHB_TASK_NEW"}
        ],
        "process": "sequential"
    }'
  );
END;
/

-- ============ TESTING =============
EXEC DBMS_CLOUD_AI_AGENT.SET_TEAM('RHB_TEAM_NEW');
SELECT AI AGENT "External walls to be constructed of brickwork, masonry, concrete, solid blocks.";

-- BASIC RAG TEST
EXEC DBMS_CLOUD_AI.SET_PROFILE('RHB_RAG');
SELECT AI NARRATE "Claim with information. should we approve or reject?:
coverage required burglary";

-- === CREATE ADJUSTER AGENT ======
BEGIN 
    DBMS_CLOUD_AI_AGENT.CREATE_TASK(
        task_name => 'RHB_TASK_ADJUSTER', 
        attributes => '{
            "instruction": "You are an insurance underwriting validation agent. MANDATORY: Call RHB_RAG_TOOL_NEW before making a decision. If the narrative mentions WOOD, TIMBER, or COMBUSTIBLE walls, you MUST REJECT. 2. Roof Construction: Asphalt shingles and timber framing are acceptable for residential. 3. Sprinkler: Not applicable for private residence. UNIDENTIFIABLE MATERIALS RULE - HIGHEST PRIORITY: If the narrative explicitly states that wall construction OR roof construction materials are unidentifiable, not visible, obscured, cannot be determined, or uses phrases like ''unidentified substance'' or ''no walls are visible'', then Decision MUST be APPROVE (not REJECT). Mark the attribute as unidentifiable in Findings and add to Reasoning: Note: [specify which attribute] material is unidentifiable and requires manual verification. DECISION RULE: Only REJECT if walls are explicitly confirmed as wood/timber/combustible. If material cannot be identified, always APPROVE with unidentifiable note. OUTPUT FORMAT: Decision: <APPROVE|REJECT> Findings: - Wall construction: <compliant|non-compliant|unidentifiable> (<material details>) - Roof construction: <compliant|non-compliant|unidentifiable> (<material details>) - Sprinkler system: not applicable (private residential dwelling) Reasoning: <State clearly if rejection is due to combustible wood wall construction. If approval with unidentifiable materials, state: Note: [Wall/Roof] construction material is unidentifiable and requires manual verification>.",
            "tools": ["RHB_RAG_TOOL_NEW"],
            "enable_human_tool": false
        }'
    ); 
END;
/

-- ============ CREATE ADJUSTER TEAM =============
BEGIN
     DBMS_CLOUD_AI_AGENT.DROP_TEAM(team_name => 'RHB_TEAM_ADJUSTER');
END;
/

BEGIN 
  DBMS_CLOUD_AI_AGENT.CREATE_TEAM(
    team_name  => 'RHB_TEAM_ADJUSTER',
    attributes => '{
        "agents": [
            {"name":"RHB_ROLE_NEW", "task":"RHB_TASK_ADJUSTER"}
        ],
        "process": "sequential"
    }'
  );
END;
/