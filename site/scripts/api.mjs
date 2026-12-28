const string = { type: "string" };
const choice = (...values) => ({ type: "string", enum: values });
const object = properties => ({ type: "object", properties, required: Object.keys(properties) });
const json = schema => ({ "application/json": { schema } });
const response = (description, schema) => ({ description, content: json(schema) });
const model = choice("gigaam-v4");
const transcription = operationId => ({
  post: {
    operationId,
    summary: "Transcribe Russian speech locally",
    description: "One request at a time. Nonempty results enter local history. Unless skipped, enabled translation sends recognized text to the configured provider.",
    requestBody: {
      required: true,
      content: {
        "multipart/form-data": {
          schema: {
            type: "object", required: ["file"],
            properties: {
              file: { type: "string", format: "binary", description: "FFmpeg-decodable audio up to 25 MiB and 300 seconds." },
              response_format: { type: "string", default: "json", description: "Only text selects plain text; all other values return JSON." },
              skip_translation: { type: "boolean", default: false, description: "Bypass translation for this request." },
            },
          },
        },
      },
    },
    responses: {
      200: {
        description: "Transcript or translation; falls back to the original on translation failure.",
        content: { ...json(object({ text: string })), "text/plain": { schema: string } },
      },
      400: response("Multipart parsing or audio decoding failed", object({ detail: string })),
      413: response("Audio limit exceeded", object({ detail: choice("Maximum 25 MiB", "Maximum 5 minutes") })),
      422: response("Invalid form", object({ detail: { type: "array", items: object({
        loc: { type: "array", items: { oneOf: [string, { type: "integer" }] } }, msg: string, type: string,
      }) } })),
    },
  },
});

export default {
  openapi: "3.0.3",
  info: { title: "Giga Dictate local HTTP API", version: "e1ef228", description: "Loopback only, no authentication. Allowed hosts: 127.0.0.1 and localhost." },
  servers: [{ url: "http://127.0.0.1:8765" }],
  security: [],
  paths: {
    "/health": { get: { operationId: "health", responses: {
      200: response("Server state", object({ model, status: choice("ready", "busy") })),
    } } },
    "/v1/models": { get: { operationId: "models", responses: {
      200: response("Local model", object({ object: choice("list"), data: {
        type: "array", minItems: 1, maxItems: 1,
        items: object({ object: choice("model"), id: model, owned_by: choice("local") }),
      } })),
    } } },
    "/v1/audio/transcriptions": transcription("transcribe"),
    "/audio/transcriptions": transcription("transcribeAlias"),
  },
};
