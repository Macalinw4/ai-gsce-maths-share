import axios from "axios";
const learningApi = axios.create({
    baseURL: process.env.NEXT_PUBLIC_LEARNING_API_URL || "http://127.0.0.1:8000",
    timeout: 60000,
});

export default learningApi;


