import OpenAi from "openai";

export async function withRetry<T>(
    fn: () => Promise<T>, 
    restries: number = 3,
    delayInSeconds: number = 1,
): Promise<T> {
    for ( let attempt = 1; attempt <= restries; attempt++ ) {
        try {
            return await fn();
        } catch (error) {
            const isRetryable = 
            error instanceof OpenAi.RateLimitError ||
            error instanceof OpenAi.APIConnectionError ||
            error instanceof OpenAi.APIConnectionTimeoutError ||
            error instanceof OpenAi.APIError &&
            (error.status === 429 || error.status >= 500);

            if (!isRetryable || attempt === restries) {
                throw error;
            }

            const exponentialDelay = Math.pow(2, attempt) * (delayInSeconds * 1000); // Exponential backoff
            console.warn(`Attempt ${attempt} failed. Retrying in ${exponentialDelay}ms...`);

            await new Promise(resolve => setTimeout(resolve, exponentialDelay));
        }
    }

    throw new Error("Unreachable code: This should never happen if the function is implemented correctly.");
}