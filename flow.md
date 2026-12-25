# Project: Offline Documentation Crawler

## 1. Project Overview

**Goal:** Build a web crawler that recursively fetches documentation websites and saves their content locally for offline reading.

**User:** Offline Reader

## 2. Core Features

1. Recursively fetch web pages and their linked resources.
2. Extract URLs from HTML and CSS documents.
3. Clean extracted URLs.
4. Normalize URLs into a consistent format.
5. Validate URLs and identify their components.
6. Filter URLs according to user-defined rules.
7. Save fetched documents and track their URLs.
8. Convert successfully fetched content URLs into relative URLs.
9. Preserve references with note to URLs that failed to fetch.
10. Provide FastAPI endpoints to manage crawling jobs and download fetched content.

## 3. Application Flow

### Phase 1: Receive User Input

The user provides the following data:

- **Starting URL:** The base URL from which crawling begins. Initially, the crawler must stay
    within the path of the user-provided URL and must not crawl beyond that path, even if the 
    discovered URLs belong to an allowed host.
- **Allowed Hosts:** Hosts that the crawler is permitted to visit.
- **Disallowed URLs:** Specific URLs that must be excluded.

Validate the request data and create a new crawl job.

### Phase 2: Recursive Crawling

Start crawling using the provided starting URL.

```text
START
  |
  v
ADD STARTING URL TO URL QUEUE
  |
  v
WHILE URL QUEUE IS NOT EMPTY
  |
  v
GET NEXT URL
  |
  v
CHECK WHETHER URL HAS ALREADY BEEN PROCESSED
  |
  +---- YES ----> SKIP URL
  |
  NO
  |
  v
FETCH URL
  |
  +---- FAILED ----> RECORD FAILED URL
  |                       |
  |                       v
  |                    CONTINUE
  |
  v
SAVE RESPONSE CONTENT
  |
  v
CHECK CONTENT-TYPE
  |
  +---- HTML ----> PROCESS HTML
  |
  +---- CSS -----> PROCESS CSS
  |
  +---- OTHER ---> FINISH PROCESSING THIS URL
                      |
                      v
                  NEXT URL
```

### Phase 3: Process HTML and CSS Content

Extract links from successfully fetched documents.

**For HTML documents:**

1. Parse the HTML content.
2. Extract relevant URLs from links, scripts, stylesheets, images and other supported elements.

**For CSS documents:**

1. Parse the CSS content.
2. Extract URLs from `url()` and supported import statements with the help of custom patterns.

### Phase 4: Process Extracted URLs

Each extracted URL goes through the following processing pipeline:

```text
EXTRACTED URL
     |
     v
CLEAN URL
     |
     v
NORMALIZE URL
     |
     v
VALIDATE URL
     |
     v
SPLIT INTO URL COMPONENTS
     |
     v
APPLY USER-DEFINED FILTERS
     |
     v
CHECK ALLOWED HOSTS
     |
     v
CHECK DISALLOWED URL RULES
     |
     v
CHECK WHETHER ALREADY PROCESSED
     |
     v
ADD ACCEPTED URLS TO QUEUE
```
- **Base Path Restriction:** During the initial crawl, only accept URLs that remain within the path of the user-provided starting URL. Do not crawl parent paths or other paths outside the starting URL's base path.

Repeat the crawling process until the queue is empty.


### Phase 5: Post-Processing

After crawling is complete, process the successfully fetched documents.

```text
```text
CRAWLING COMPLETED
       |
       v
GET ALL SUCCESSFULLY FETCHED DOCUMENTS
       |
       v
FOR EACH DOCUMENT
       |
       v
OPEN DOCUMENT
       |
       v
IDENTIFY DOCUMENT'S BASE URL
       |
       v
EXTRACT ALL URL REFERENCES
       |
       v
FOR EACH URL REFERENCE
       |
       v
RESOLVE URL AGAINST DOCUMENT'S BASE URL
       |
       v
CHECK WHETHER RESOURCE WAS FETCHED SUCCESSFULLY
       |
       +---- YES ----> GET LOCAL FILE PATH
       |                     |
       |                     v
       |              CONVERT TO RELATIVE PATH
       |
       +---- NO -----> PRESERVE ORIGINAL URL
                             |
                             v
                      APPEND FAILURE NOTE
       |
       v
UPDATE URL REFERENCE IN DOCUMENT
       |
       v
REPEAT UNTIL ALL URL REFERENCES ARE PROCESSED
       |
       v
SAVE UPDATED DOCUMENT
       |
       v
REPEAT UNTIL ALL DOCUMENTS ARE PROCESSED
       |
       v
POST-PROCESSING COMPLETED
```
```

**Important Rules:**

- Convert a URL to a relative path only if its corresponding resource was fetched and saved successfully.
- Keep the original URL unchanged if its resource could not be fetched, and append a note indicating the failure.
- Generate relative paths based on the document's location and the resource's local file path.
- Preserve the original document structure and content, modifying only the URL references that need to be converted.

### Phase 6: Complete the Crawl Job

After post-processing:

1. Save all final document changes.
2. Record failed URLs and their failure reasons.
3. Update the crawl job status.
4. Append the final job event.
5. Mark the job as `Done` if successful or `Error` if an unrecoverable error occurs.

### Phase 7: Provide Results to the User

Expose the following functionality through FastAPI:

- Create and start a crawl job.
- Receive live crawling events through Server-Sent Events (SSE).
- Download the fetched folder as a ZIP archive.

---

## 4. System Components

| Component     | Responsibility                                                  |
| ------------- | --------------------------------------------------------------- |
| Fetcher       | Fetch URLs and retrieve response content.                       |
| Parser        | Extract URLs from HTML and CSS documents.                       |
| Cleaner       | Remove unwanted URL characters and clean extracted URLs.        |
| Normalizer    | Convert URLs into a consistent format.                          |
| Validator     | Validate URLs and split them into their components.             |
| Filter        | Apply user-defined URL and host restrictions.                   |
| Saver         | Save fetched content, URLs and crawl information.               |
| Converter     | Convert successfully fetched resource URLs into relative paths. |
| Crawl Handler | Manage the crawling lifecycle, job status and errors.           |
| API           | Expose crawling, event streaming and ZIP download endpoints.    |

## 5. Overall System Flow

```text
USER
  |
  v
FASTAPI
  |
  v
CREATE CRAWL JOB
  |
  v
CRAWL HANDLER
  |
  v
FETCHER
  |
  v
SAVE CONTENT
  |
  v
PARSER
  |
  v
CLEANER
  |
  v
NORMALIZER
  |
  v
VALIDATOR
  |
  v
FILTER
  |
  v
ADD ACCEPTED URLS TO QUEUE
  |
  +---------- REPEAT UNTIL QUEUE IS EMPTY
  |
  v
POST-PROCESSING
  |
  v
CONVERTER
  |
  v
SAVER
  |
  v
UPDATE JOB STATUS
  |
  v
CREATE ZIP ARCHIVE WHEN REQUESTED
  |
  v
USER DOWNLOADS OFFLINE DOCUMENTATION
```

## 6. API Endpoints

| Method | Endpoint                 | Responsibility                                 |
| ------ | ------------------------ | ---------------------------------------------- |
| POST   | `/crawl`                 | Create and start a crawl job.                  |
| GET    | `/crawl/{job_id}/events` | Stream live crawling events using SSE.         |
| GET    | `/crawl/{job_id}/zip`    | Download the fetched content as a ZIP archive. |
