/**
 * STRESS TEST SUITE FOR JASVASCRIPT URL EXTRACTION / PARSING
 */

// =========================================================
// 1. TEMPLATE LITERALS & STRING INTERPOLATION
// =========================================================
const domain = tag `tes\`t.exam${2}ple.com`;



const domain = "cdn.example.com\
this is fine and great\
";
const path = "assets/v2";
const file = "app";
const ext = "js";

const url_tl1 = `https://${domain}/${path}/${file}.${ext}`;
const url_tl2 = `https://${domain}/images/${`nested_${file}`}.png`;

const url_tl3 = `
    /multiline/template/
    literal/asset.css
`;

const url_tl4 = `/api/v1/users/${userId}/posts?sort=${sortOrder}#comments`;

// Multiline template with line-continuation slashes
const url_tl5 = `https://example.com/\
assets/\
script.js`;

// =========================================================
// 2. STRING CONCATENATION & SPLIT STRINGS
// =========================================================
const url_concat1 = "https://" + "cdn.example.com" + "/static/script.js";
const url_concat2 = "/api/" + "v1/" + 'users/' + `data.json`;
const url_concat3 = "https://example.com/" + 
                    "split/across/"+ 
                    "multiple/lines.pdf";

// Escaped quotes inside strings
const url_escaped1 = 'https://example.com/path_with_\'single\'_quotes';
const url_escaped2 = "https://example.com/path_with_\"double\"_quotes";
const url_escaped3 = "https:\/\/example.com\/escaped\/slashes\/image.jpg";


// =========================================================
// 3. COMMON API & FETCH CLIENT PATTERNS
// =========================================================
// Native fetch
fetch("/api/v1/endpoint_fetch");
fetch('https://api.example.com/v2/fetch_absolute', { method: 'POST' });

// Axios / Client abstractions
axios.get("/api/v1/endpoint_axios");
axios.post('https://api.example.com/v2/axios_post', { data: 1 });
axios({ method: 'get', url: '/api/v1/axios_object_config' });

// XMLHttpRequest
const xhr = new XMLHttpRequest();
xhr.open("GET", "/api/v1/endpoint_xhr", true);

// WebSockets & EventSource
const socket = new WebSocket("wss://stream.example.com/live");
const eventSource = new EventSource("https://events.example.com/sse");


// =========================================================
// 4. BROWSER NAVIGATION & REDIRECT TARGETS
// =========================================================
window.location = "/redirect/win_location";
window.location.href = "https://example.com/redirect/win_href";
document.location = "/redirect/doc_location";
location.assign("/redirect/location_assign");
location.replace("https://example.com/redirect/location_replace");
history.pushState({}, "", "/navigation/push_state");
history.replaceState({}, "", "https://example.com/navigation/replace_state");


// =========================================================
// 5. DYNAMIC DOM ELEMENT CREATION & ASSET LOADING
// =========================================================
// Image preload
const img = new Image();
img.src = "https://cdn.example.com/images/preloaded.png";

// Script injection
const script = document.createElement("script");
script.src = "/static/js/dynamically_injected.js";
document.head.appendChild(script);

// Link tag (CSS) injection
const link = document.createElement("link");
link.rel = "stylesheet";
link.href = "https://cdn.example.com/css/injected_style.css";

// Audio/Video preloads
const audio = new Audio("/media/sound_effect.mp3");


// =========================================================
// 6. WORKERS, SERVICE WORKERS & IMPORTS
// =========================================================
import staticImport from 'https://cdn.example.com/modules/static_module.mjs';
const dynamicImport = import('/modules/dynamic_import.mjs');

const myWorker = new Worker('/workers/background_task.js');
navigator.serviceWorker.register('/sw/service_worker.js');

// CSS inside JS (CSS-in-JS / Styled Components)
const styles = `
    background-image: url('https://cdn.example.com/bg/texture.png');
    font-family: url(/fonts/custom_font.woff2);
`;


// =========================================================
// 7. COMPLEX DATA STRUCTURES (OBJECTS, ARRAYS, MAPS)
// =========================================================
const apiEndpoints = {
    auth: {
        login: "/api/v1/auth/login",
        register: "https://auth.example.com/v1/register",
    },
    cdnAssets: [
        "/static/img/avatar.jpg",
        "https://cdn.example.com/assets/banner.png",
        "//cdn.example.com/protocol_relative.js"
    ]
};


// =========================================================
// 8. OBFUSCATION, REGEX & SCRIPT EDGE CASES (THE TRAPS)
// =========================================================
// 1. False Positive: Code that LOOKS like a URL inside a Regex Literal
const urlRegex = /https:\/\/example\.com\/do_not_extract_this_fake_url/g;
const commentTest = "// https://example.com/fake_url_in_comment.png";

/* 
 * Multi-line comment block
 * https://example.com/fake_url_in_multiline_comment.zip
 */

// 2. Base64 Encoded URLs
const base64Url = "aHR0cHM6Ly9leGFtcGxlLmNvbS9kZWNvZGVkX2Jhc2U2NF91cmw="; 

// 3. Array Join trick (Used in obfuscated code)
const hiddenUrl = ["https://", "example.com", "/joined/", "path.html"].join("");

// 4. String replacements / Rotations
const encodedPath = "/a_p_i/v_1/r_e_s_o_u_r_c_e".replace(/_/g, "");

// 5. Encoded HTML Entities inside JS strings
const entityUrl = "/search?q=foo&amp;category=bar";

// 6. Protocol-relative and Web-spec schemes
const scheme1 = "//cdn.example.com/file_proto_rel.js";
const scheme2 = "blob:https://example.com/9b1deb4d-3b7d-4bad-9bdd-2b0d7b3dcb6d";
const scheme3 = "data:image/svg+xml;utf8,<svg></svg>";