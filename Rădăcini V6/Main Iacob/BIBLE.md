# RADA Multi-Agent System - Master Document

> **Project**: Rădăcini Auto Group Voice Agent
> **Version**: V6 → V7 (Multi-Agent Refactor)
> **Last Updated**: 2026-01-29

---

## Purpose

This folder contains the complete voice agent system for Rădăcini Auto Group. The system handles inbound customer calls for service appointments, new car sales, and used car sales.

**V6** was a monolithic single-agent design (~1500 lines). **V7** splits this into a multi-agent architecture using ElevenLabs Workflows for better maintainability, focused context, and cleaner logic.

---

## Folder Contents

### Reference Documents

| File | Purpose |
|------|---------|
| `BIBLE.md` | This file. Master index explaining everything in the folder. |
| `Behaviour and Structure.md` | Analysis of the original V6 prompt. Documents all flows, tools, variables, and rules. Use as reference when making changes. |

### Original V6 Files

| File | Purpose |
|------|---------|
| `20260129_133307_agtvrsn_4101kg4rejyge8pa15zbr73tq2b7.json` | ElevenLabs export of V6 agent (full config including ASR keywords, voice settings, etc.) |
| `20260129_133307_v1_PROMPT_agtvrsn_4101kg4rejyge8pa15zbr73tq2b7.md` | V6 prompt with ElevenLabs metadata header |
| `WIP.MD` | V6 prompt raw content (same as above, without metadata header) |

### V7 Multi-Agent Prompts

| File | Purpose | Inherits From |
|------|---------|---------------|
| `Shared Foundation.md` | Universal rules all agents follow: persona, communication, pronunciation, data handling, errors, GDPR, transfer logic | — |
| `Orchestrator.md` | Routes calls, handles general inquiries, transfers to specialized agents | Shared Foundation |
| `Service Agent.md` | Handles service appointments: revizie, ITP, diagnoza, callback requests (piese, caroserii, anvelope, oferta) | Shared Foundation |
| `Sales Agent.md` | Handles car sales: new vehicles, used vehicles | Shared Foundation |

---

## Architecture Overview

```
                         ┌──────────────────────┐
                         │    ORCHESTRATOR      │
                         │                      │
                         │  • Greeting          │
                         │  • Intent detection  │
                         │  • General inquiries │
                         │  • Routing           │
                         └──────────┬───────────┘
                                    │
                    ┌───────────────┴───────────────┐
                    │                               │
                    ▼                               ▼
        ┌───────────────────┐           ┌───────────────────┐
        │   SERVICE AGENT   │           │    SALES AGENT    │
        │                   │           │                   │
        │  • Revizie        │           │  • New cars       │
        │  • ITP            │◄─────────►│  • Used cars      │
        │  • Diagnoza       │ (transfer │                   │
        │  • Callbacks      │  if mind  │                   │
        │    (piese, etc.)  │  changes) │                   │
        └───────────────────┘           └───────────────────┘
```

### Transfer Logic
- **Orchestrator → Service Agent**: Customer mentions service, revizie, ITP, repairs, parts, etc.
- **Orchestrator → Sales Agent**: Customer mentions buying a car (new or used)
- **Service ↔ Sales**: Customer changes mind mid-conversation (bidirectional transfer possible)
- **Any Agent → Human**: Currently disabled. Use `email_locatie` fallback instead.

---

## How to Use These Files

### For ElevenLabs Setup

1. **Create Workflow** with 3 agents (Orchestrator, Service, Sales)

2. **For each agent's system prompt**:
   - Copy entire content of `Shared Foundation.md`
   - Then append the agent-specific content (`Orchestrator.md`, `Service Agent.md`, or `Sales Agent.md`)

3. **Configure tools** per agent as documented in each file

4. **Set up transfer rules** between agents using `transfer_to_agent` system tool

### For Making Changes

1. **Universal change** (affects all agents): Edit `Shared Foundation.md`
2. **Flow-specific change**: Edit the relevant agent file
3. **Reference the original**: Check `Behaviour and Structure.md` for context on why rules exist
4. **Update this Bible** if you add/remove files

---

## Tools by Agent

### Orchestrator
| Tool | Purpose |
|------|---------|
| `transfer_to_agent` | Route to Service or Sales agent |
| `email_locatie` | Fallback lead creation |
| `end_call` | Terminate call |

### Service Agent
| Tool | Purpose |
|------|---------|
| `validate_licence_plate_number` | Validate plate, retrieve vehicle data |
| `get_service_brands` | List of serviced brands |
| `get_service_locations` | Find service locations for brand + work |
| `get_available_service_timeslots` | Get available appointment slots |
| `create_appointment` | Create service appointment |
| `callback_appointment` | Create callback request |
| `email_locatie` | Fallback lead creation |
| `transfer_to_agent` | Transfer to Sales if needed |
| `end_call` | Terminate call |

### Sales Agent
| Tool | Purpose |
|------|---------|
| `insert_lead` | Create new car sales lead |
| `get_sh_car_data` | Verify used car by listing ID |
| `create_lead_sh` | Create used car sales lead |
| `email_locatie` | Fallback lead creation |
| `transfer_to_agent` | Transfer to Service if needed |
| `end_call` | Terminate call |

---

## Variables Quick Reference

### Shared (All Agents)
- `<nume_client>`, `<prenume_client>` - Customer name
- `<nr_tel_client>` - Phone (07XXXXXXXX)
- `<email_client>` - Email
- `<GDPR_radacini>`, `<GDPR_prod>` - Consent flags

### Service Agent
- `<marca>`, `<model>`, `<licno>`, `<km>`, `<serie_sasiu>` - Vehicle
- `<lucrare>` - Work type
- `<locatie_dorita>`, `<locatie>` - Location
- `<data>`, `<ora>` - Appointment time

### Sales Agent
- `<make>`, `<model>`, `<showroom>` - New car
- `<cod_anunt>`, `<sursa>`, `<marca>`, `<model>` - Used car
- `<note>` - Notes

---

## Maintenance Notes

### Why Rules Exist
Many "FORBIDDEN" and "CRITICAL" rules in the original prompt came from production issues:
- STT misinterpretations (licence plates, emails)
- Cross-language pronunciation bleeding (Romanian words said in English/French)
- Agent loops (asking for already-provided information)
- Premature call endings
- Fabricated data in tool calls

**Do not remove restrictions without understanding why they were added.**

### Testing Checklist
When modifying any agent, test:
- [ ] Licence plate capture (București plates, county plates, unclear audio)
- [ ] Phone number validation
- [ ] Email confirmation flow
- [ ] GDPR consent capture
- [ ] Transfer between agents
- [ ] Error handling (tool failures)
- [ ] Call ending protocol

---

## Version History

| Version | Date | Changes |
|---------|------|---------|
| V6 | 2026-01-29 | Monolithic single-agent (baseline for V7) |
| V7 | In Progress | Multi-agent refactor (Orchestrator + Service + Sales) |
