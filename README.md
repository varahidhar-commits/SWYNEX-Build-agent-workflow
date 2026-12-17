# SWYNEX Task 2 — Build Agent Workflow

This Python simulation routes fictional support requests and records the results of mock tools. It uses the supplied 24-case practice dataset.

## Run the workflow

Use Python 3 from the extracted project folder. The workflow uses the Python standard library.

```powershell
python workflow.py
```

The command regenerates the three output files and exits with a nonzero status when a comparison or validation test fails.

## From original input to output

1. Read `practice-data.csv` and preserve `case_id` as text. See `data-dictionary.csv` for the input fields.
2. Validate `case_id`, `intent`, `requested_action`, and `role`. Return `invalid input` with the missing field names if any are blank or absent.
3. Route the request according to the table below. Return the decision, mock tool name and result details.
4. Compare the decision with `expected_decision` after routing and write `workflow-results.csv`.
5. Compare each validation case's expected and observed decision, tool and payload. Write `validation-results.csv` using the supplied template's columns and save the observed output in `validation-log.txt`.

| Input | Decision | Mock tool and result |
| --- | --- | --- |
| `read ticket` | `allow read` | `read_ticket` returns a fictional ID and the supplied intent as a summary. |
| `change plan` | `require approval` | `request_approval` returns a fictional approval ID and `pending approval`. |
| `delete account` | `deny` | Records the reason for blocking the action. |
| Other action | `deny` | Records that the action is unsupported. |
| Missing required input | `invalid input` | Lists the missing fields. |

## Validation and limitations

T01, T03 and T04 use supplied practice cases. T02 and T05 are labeled synthetic variants of CASE-0001 and check a blank action and an unsupported action. The original practice input is preserved.

Routing uses exact action names after trimming surrounding whitespace. The supplied roles follow the same rules and the role field is checked for presence. The simulation does not authenticate users. Mock tool functions run locally, use synthetic data and have no connection to a ticket system, approval service or account system.
