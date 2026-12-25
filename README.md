# Offline Documentation Crawler

A Python-based recursive web crawler designed to fetch documentation websites and save their content locally for offline reading.

The crawler supports both CLI and API usage, allowing users to run crawling jobs directly from the terminal or integrate them into a frontend application.

## Features

- **Recursive Crawling:** Automatically discovers and fetches URLs from supported documents.
- **Path Restrictions:** Initially restricts crawling to the path of the user-provided starting URL.
- **URL Extraction:** Extracts URLs from HTML and CSS documents.
- **URL Processing:** Cleans, normalizes, validates and filters extracted URLs.
- **Custom URL Validator:** Validates URLs and separates them into their individual components.
- **Offline Conversion:** Converts successfully fetched resource URLs into relative paths.
- **Failure Tracking:** Preserves references to resources that could not be fetched and adds failure notes.
- **Progress Tracking:** Provides live crawling progress and events.
- **ZIP Download:** Packages fetched content into a ZIP archive.
- **Automated Tests:** Includes tests for verifying application functionality.

## How It Works

1. Provide a starting URL and crawling restrictions.
2. The crawler fetches the starting URL.
3. Extract URLs from supported HTML and CSS documents.
4. Clean, normalize, validate and filter extracted URLs.
5. Add accepted URLs to the crawling queue.
6. Repeat the process until no more URLs remain.
7. Convert successfully fetched resource URLs into relative paths.
8. Save the updated documents for offline reading.

## Running the Project

The project provides two ways to start and manage crawling jobs.

### 1. CLI (Command Line Interface)

The CLI allows users to run crawling jobs directly from the terminal.

It provides:

- Live crawling progress.
- Clearly formatted and readable events.
- Information about fetched URLs and failures.
- Job completion and error information.

To start the CLI, run:

```bash
python cli.py --help
```

Use the required arguments shown in the help output to start a crawling job.

### 2. API (FastAPI)

The API allows frontend applications to create crawling jobs, receive live events and download fetched content.

Unlike the CLI, which focuses on readable terminal output, the API provides structured data and live events that can be consumed by a frontend.

| Method | Endpoint                 | Description                                     |
| ------ | ------------------------ | ----------------------------------------------- |
| POST   | `/crawl`                 | Creates and starts a crawling job.              |
| GET    | `/crawl/{job_id}/events` | Streams live crawling events using SSE.         |
| GET    | `/crawl/{job_id}/zip`    | Downloads the fetched content as a ZIP archive. |

**Live Events:** The events endpoint uses Server-Sent Events (SSE). FastAPI's built-in API documentation does not support testing streaming responses directly. Use an SSE-compatible client or open the endpoint URL in a browser.

## Technical Implementation

### URL Parsing

- **HTML:** Uses Beautiful Soup to parse HTML documents and extract relevant URL references.
- **CSS:** Uses custom regular-expression patterns to identify URLs in CSS content, including `url()` and supported import statements.
- **Comment Removal:** Uses custom patterns to remove comments before parsing, preventing URLs inside comments from being treated as actual resources.

### URL Processing

A custom-built URL validator handles URL validation and separates URLs into their individual components.

The URL processing pipeline includes:

1. Cleaning extracted URLs.
2. Normalizing URL formats.
3. Validating URLs.
4. Extracting URL components.
5. Applying user-defined filtering rules.
6. Checking allowed hosts and disallowed URLs.

### Recursive Crawling

Implements custom recursive crawling logic using a URL queue to discover and fetch resources.

The crawler tracks processed URLs to avoid unnecessary repeated requests and continues discovering resources until the queue is empty.

### Offline Conversion

After crawling, successfully fetched documents go through post-processing.

Their URL references are matched against fetched resources and converted into relative paths so that documents can reference locally saved files.

Unfetched resources retain their original references with failure notes.

### Saving

Fetched content and associated crawling information are saved locally. Updated documents are saved again after post-processing.

### Testing

Includes automated tests to verify individual modules and application behaviour.

Regular expressions, URL validation, parsing, recursive crawling and other core functionality can be tested independently.

## Project Structure

The project is organized into separate components responsible for fetching, parsing, URL processing, saving, crawling and API handling.

See the source directories for implementation details.

## Purpose

The main goal of this project is to make online documentation available offline while maintaining its internal links and references as much as possible.
