import axios from 'axios'

export default axios.create({ baseURL: 'http://127.0.0.1:9041', timeout: 10000 })
