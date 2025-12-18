# Architecture and Design Patterns Documentation

## System Architecture

### Layered Architecture

The system follows a **3-tier layered architecture**:

```
┌─────────────────────────────────┐
│      Presentation Layer          │
│   (Routes/Controllers)           │
└──────────────┬──────────────────┘
               │
┌──────────────▼──────────────────┐
│      Business Logic Layer        │
│   (Services)                     │
└──────────────┬──────────────────┘
               │
┌──────────────▼──────────────────┐
│      Data Access Layer           │
│   (Repositories)                 │
└──────────────┬──────────────────┘
               │
┌──────────────▼──────────────────┐
│      Database Layer              │
│   (SQLAlchemy Models)           │
└──────────────────────────────────┘
```

### SOLID Principles Application

#### 1. Single Responsibility Principle (SRP)

**Models**: Each model represents one entity
- `User` - Only handles user data
- `Room` - Only handles room data
- `Booking` - Only handles booking data

**Repositories**: Each repository handles one entity type
- `UserRepository` - Only user data access
- `RoomRepository` - Only room data access
- `BookingRepository` - Only booking data access

**Services**: Each service handles one business domain
- `BookingServiceLayer` - Only booking business logic
- `RoomServiceLayer` - Only room business logic
- `ReportServiceLayer` - Only report generation

**Example**:
```python
class BookingServiceLayer:
    """Single Responsibility: Manages booking business logic"""
    def create_booking(self, ...):
        # Only booking-related logic
```

#### 2. Open/Closed Principle (OCP)

**Strategy Pattern**: New pricing strategies can be added without modifying existing code
```python
# New strategy can be added without changing existing code
class WeekendPricingStrategy(PricingStrategy):
    def calculate(self, base_price, nights, services):
        # New pricing logic
        pass
```

**Observer Pattern**: New observers can be added without modifying subject
```python
# New observer can be added without changing BookingNotifier
class SMSNotificationObserver(Observer):
    def update(self, event, data):
        # New notification method
        pass
```

**Factory Pattern**: New factory methods can be added without modifying existing ones
```python
# New factory method can be added
class RoomFactory:
    @staticmethod
    def create_presidential(price, capacity):
        # New room type
        pass
```

#### 3. Liskov Substitution Principle (LSP)

All repository implementations can be substituted for the `Repository` interface:
```python
# Any repository can be used where Repository is expected
def process_entity(repo: Repository):
    entity = repo.find_by_id(1)  # Works with any repository
```

All pricing strategies can be substituted for `PricingStrategy`:
```python
# Any strategy can be used
context = PricingContext()
context.set_strategy(StandardPricingStrategy())  # or LongStayPricingStrategy()
```

#### 4. Interface Segregation Principle (ISP)

The `Repository` interface contains only methods that all repositories need:
```python
class Repository(ABC):
    @abstractmethod
    def find_by_id(self, id: int) -> Optional[T]:
        pass
    # Only essential methods, no unnecessary methods
```

#### 5. Dependency Inversion Principle (DIP)

High-level modules (Services) depend on abstractions (Repository interface), not concrete implementations:
```python
class BookingServiceLayer:
    def __init__(self, booking_repo: BookingRepository = None):
        # Depends on abstraction, not concrete implementation
        self.booking_repo = booking_repo or BookingRepository()
```

## Design Patterns Implementation

### 1. Repository Pattern

**Purpose**: Abstract data access layer, separate business logic from data persistence

**Implementation**:
```python
# Abstract interface
class Repository(ABC):
    @abstractmethod
    def find_by_id(self, id: int) -> Optional[T]:
        pass

# Concrete implementation
class UserRepository(Repository):
    def find_by_id(self, id: int) -> Optional[User]:
        return User.query.get(id)
```

**Benefits**:
- **Testability**: Easy to mock repositories for testing
- **Flexibility**: Can switch database implementations
- **Separation of Concerns**: Business logic doesn't know about SQL

**Where Used**:
- `UserRepository` - User data access
- `RoomRepository` - Room data access
- `BookingRepository` - Booking data access
- `ServiceRepository` - Service data access

### 2. Strategy Pattern

**Purpose**: Encapsulate different pricing algorithms, make them interchangeable

**Implementation**:
```python
# Strategy interface
class PricingStrategy(ABC):
    @abstractmethod
    def calculate(self, base_price, nights, services) -> float:
        pass

# Concrete strategies
class StandardPricingStrategy(PricingStrategy):
    def calculate(self, base_price, nights, services):
        return base_price * nights + services_total

class LongStayPricingStrategy(PricingStrategy):
    def calculate(self, base_price, nights, services):
        if nights >= 7:
            return (base_price * nights * 0.9) + services_total
        return base_price * nights + services_total

# Context
class PricingContext:
    def __init__(self, strategy: PricingStrategy):
        self._strategy = strategy
    
    def calculate_price(self, base_price, nights, services):
        return self._strategy.calculate(base_price, nights, services)
```

**Benefits**:
- **Flexibility**: Easy to add new pricing strategies
- **Open/Closed**: Open for extension, closed for modification
- **Testability**: Each strategy can be tested independently

**Where Used**:
- `BookingServiceLayer._calculate_price()` - Applies appropriate pricing strategy
- Supports: Standard, Long Stay, Bonus Points, Composite strategies

### 3. Observer Pattern

**Purpose**: Implement event notification system, decouple event source from event handlers

**Implementation**:
```python
# Subject interface
class Subject(ABC):
    def attach(self, observer: Observer):
        self._observers.append(observer)
    
    def notify(self, event: str, data: dict):
        for observer in self._observers:
            observer.update(event, data)

# Observer interface
class Observer(ABC):
    @abstractmethod
    def update(self, event: str, data: dict):
        pass

# Concrete subject
class BookingNotifier(Subject):
    def booking_created(self, booking_data):
        self.notify('booking_created', booking_data)

# Concrete observers
class EmailNotificationObserver(Observer):
    def update(self, event, data):
        # Send email
        pass

class BonusPointsObserver(Observer):
    def update(self, event, data):
        # Log bonus points
        pass
```

**Benefits**:
- **Loose Coupling**: Subject doesn't know about concrete observers
- **Extensibility**: New observers can be added easily
- **Separation**: Notification logic separated from business logic

**Where Used**:
- `BookingServiceLayer` - Notifies observers on booking events
- Observers: Email, Bonus Points, Logging

### 4. Factory Pattern

**Purpose**: Encapsulate object creation logic, provide convenient creation methods

**Implementation**:
```python
class RoomFactory:
    @staticmethod
    def create_economy(price, capacity):
        return Room(
            category='economy',
            price_per_night=price,
            capacity=capacity,
            amenities='WiFi, TV'
        )
    
    @staticmethod
    def create_standard(price, capacity):
        return Room(
            category='standard',
            price_per_night=price,
            capacity=capacity,
            amenities='WiFi, TV, Mini-bar, Air conditioning'
        )
```

**Benefits**:
- **Encapsulation**: Creation logic centralized
- **Consistency**: Ensures objects created with correct defaults
- **Maintainability**: Changes to creation logic in one place

**Where Used**:
- `RoomFactory` - Creates rooms with predefined configurations
- `ServiceFactory` - Creates services by type

### 5. Service Layer Pattern

**Purpose**: Separate business logic from presentation and data access

**Implementation**:
```python
class BookingServiceLayer:
    def __init__(self, booking_repo, room_repo, user_repo):
        # Dependency injection
        self.booking_repo = booking_repo
        self.room_repo = room_repo
        self.user_repo = user_repo
    
    def create_booking(self, user_id, room_id, check_in, check_out):
        # Business logic here
        # 1. Validate
        # 2. Check availability
        # 3. Calculate price
        # 4. Create booking
        # 5. Notify observers
        pass
```

**Benefits**:
- **Separation of Concerns**: Business logic separate from routes and repositories
- **Reusability**: Business logic can be reused
- **Testability**: Easy to test business logic independently

**Where Used**:
- `BookingServiceLayer` - Booking business logic
- `RoomServiceLayer` - Room business logic
- `ReportServiceLayer` - Report generation logic
- `AuthServiceLayer` - Authentication logic

## GRASP Patterns

### 1. Creator
- **Repositories** create entities (Repository pattern)
- **Factories** create domain objects (Factory pattern)

### 2. Information Expert
- **Models** know how to convert themselves to dictionaries (`to_dict()`)
- **Booking** knows how to calculate nights (`calculate_nights()`)

### 3. Low Coupling
- Services depend on repository interfaces, not implementations
- Observers are decoupled from subjects

### 4. High Cohesion
- Each service handles one business domain
- Each repository handles one entity type

### 5. Controller
- **Routes** act as controllers, delegate to services
- **Services** coordinate between repositories

### 6. Polymorphism
- Different pricing strategies used polymorphically
- Different observers used polymorphically

## Architectural Styles

### 1. Layered Architecture
- **Presentation Layer**: Routes handle HTTP requests
- **Business Layer**: Services contain business logic
- **Data Access Layer**: Repositories handle data persistence
- **Domain Layer**: Models represent business entities

### 2. Dependency Injection
- All dependencies injected via constructors
- Enables easy testing and loose coupling

### 3. RESTful API
- Routes follow REST conventions
- HTTP methods map to operations (GET, POST, PUT, DELETE)

## Code Quality Improvements

### Type Hints
- All methods have type hints for better IDE support and documentation
- Example: `def find_by_id(self, id: int) -> Optional[User]:`

### Docstrings
- All classes and methods have docstrings
- Explains purpose, parameters, and return values

### Error Handling
- Services raise appropriate exceptions
- Routes handle exceptions and return proper HTTP status codes

### Validation
- Input validation in services
- Business rule validation before operations

## Testing Considerations

### Dependency Injection Benefits
```python
# Easy to test with mock repositories
mock_repo = MockBookingRepository()
service = BookingServiceLayer(booking_repo=mock_repo)
# Test service logic without database
```

### Repository Pattern Benefits
```python
# Can create in-memory repository for testing
class InMemoryUserRepository(Repository):
    def __init__(self):
        self.users = {}
    # Implement interface without database
```

## Summary

The system follows **SOLID principles** and uses **GoF design patterns** to create:
- **Maintainable** code with clear separation of concerns
- **Extensible** code that can grow without breaking existing functionality
- **Testable** code with dependency injection and interfaces
- **Clean** architecture with proper layering

**Patterns Used**:
1. Repository Pattern - Data access abstraction
2. Strategy Pattern - Flexible pricing
3. Observer Pattern - Event notifications
4. Factory Pattern - Object creation
5. Service Layer Pattern - Business logic organization

**Principles Applied**:
- Single Responsibility - Each class has one reason to change
- Open/Closed - Open for extension, closed for modification
- Liskov Substitution - Subtypes are substitutable
- Interface Segregation - Small, focused interfaces
- Dependency Inversion - Depend on abstractions

