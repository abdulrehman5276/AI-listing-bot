    import axios from "axios";

export async function generateProduct(command) {
  try {
    const response = await axios.post("http://localhost:11434/api/generate", {
      model: "llama3",
      prompt: `
You are a Daraz Pakistan SEO expert for shoe listings.
Generate:
- Title
- 5 Bullet Highlights
- Full Description
- Suggested Price in PKR

Product instruction: ${command}
`,
      stream: false
    });

    return response.data.response;
  } catch (error) {
    console.error("AI Error:", error.message);
  }
}