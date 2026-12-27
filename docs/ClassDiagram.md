# Class Diagram
```mermaid
classDiagram
  class ILogTracker { <<abstract>> +record_log(entry) +get_frequency_by_status() }
  ILogTracker <|.. MemoryLogTracker
  class IPaymentMethod { <<abstract>> +pay(amount) }
  IPaymentMethod <|.. QrisPayment
  IPaymentMethod <|.. MBankingPayment
  IPaymentMethod <|.. EWalletPayment
  class IAIEvaluator { <<abstract>> +evaluate(review, reference) }
  IAIEvaluator <|.. MockAIEvaluator
  IAIEvaluator <|.. LocalRuleEvaluator
  IAIEvaluator <|.. ResilientEvaluator
  class IReportGenerator { <<abstract>> +generate() }
  class IDataExporter { <<abstract>> +export(rows) }
  IReportGenerator <|.. SalesReportGenerator
  IDataExporter <|.. CsvExporter
  class AuditService
  AuditService --> ILogRepository
  BookingService --> IBookingRepository
  IBookingRepository <|.. Repository
  BookingService o-- IPaymentMethod
  BookingService ..> Studio
  ReviewService o-- IAIEvaluator
  AuthService --> Repository
  FilmService --> Repository
```
