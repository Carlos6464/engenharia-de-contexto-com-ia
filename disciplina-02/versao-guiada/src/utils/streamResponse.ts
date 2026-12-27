import type { History } from "../types.ts";
import { openai } from "../clients/openai.ts";


export async function streamResponse(history: History[], system = "Você é um assistente útil e prestativo.") {
    let fullResponse = "";

    const response = await openai.chat.completions.create({
        model: "gpt-4o-mini",
        messages: [
            {role: "system", content: system},
            ...
            history],
        stream: true,
    });

    for await (const chunk of response) {
        const delta = chunk.choices[0]?.delta?.content;
        if (delta) {
            process.stdout.write(delta);
            fullResponse += delta;
        }
        
    }

    return fullResponse;
}