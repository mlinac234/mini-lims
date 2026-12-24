# User requirements

What the laboratory needs from Mini LIMS. Requirements describe the need, not
how the program meets it.

## Access

| ID | Requirement |
|---|---|
| URS-01 | The system shall show and accept laboratory data only after the user has logged in. |
| URS-02 | The system shall refuse a wrong username or password, and shall never store a password in readable form. |

## Samples

| ID | Requirement |
|---|---|
| URS-03 | Every sample shall have a code, a location, a collection time and the name of the user who received it. A collection time more than one day in the future shall be refused. |
| URS-04 | Two samples shall not have the same code. |

## Results and limits

| ID | Requirement |
|---|---|
| URS-05 | Every result shall be stored with its sample, parameter, unit, the user who entered it and the time of entry. A sample shall have at most one current result per parameter. |
| URS-06 | The system shall refuse a result that is not a number or cannot be a real measurement: pH below 0 or above 14, or a negative value of any other parameter. A possible value outside the legal limits shall be accepted and marked. |
| URS-07 | The system shall mark a result below the lower limit as LOW, above the upper limit as HIGH, and otherwise as OK. A value equal to a limit is OK. |
| URS-08 | The limits shall be those of the Croatian drinking water ordinance (NN 64/2023, corrected by NN 88/2023), Annex I. |

## Corrections

| ID | Requirement |
|---|---|
| URS-09 | Every correction of a result shall record the old value, the new value, the user, the time and a reason. A correction without a reason shall be refused. |
| URS-10 | A stored result shall not be changed without a correction record, and shall not be deleted. Correction records shall not be changed or deleted. |

## Report

| ID | Requirement |
|---|---|
| URS-11 | The PDF report shall show the sample data, every result with its unit, limits and status, a conclusion, all corrections, and who created the report and when. |

## Operation

| ID | Requirement |
|---|---|
| URS-12 | Stored data shall be kept when the system is restarted or its container is replaced. |
