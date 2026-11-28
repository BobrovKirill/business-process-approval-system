import { DataSource } from 'typeorm'
import { getDatabaseOptions } from '../config/database.config.js'
import 'reflect-metadata'

export default new DataSource(getDatabaseOptions())
