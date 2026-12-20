// Who may do what in the back office, as Cedar policies.
// Permits grant; any matching forbid wins over permits.

@id("staff-refunds")
permit (principal in Role::"staff",
        action == Action::"refund", resource)
when { context.amount <= 2000 };

@id("manager-refunds")
permit (principal in Role::"manager",
        action == Action::"refund", resource)
when { context.amount <= 10000 };

@id("only-delivered-orders")
forbid (principal, action == Action::"refund", resource)
unless { resource.status == "delivered" };

@id("own-branch-only")
forbid (principal, action == Action::"refund", resource)
unless { principal.branch == resource.branch ||
         principal in Role::"manager" };

@id("business-hours")
forbid (principal, action == Action::"refund", resource)
when { context.hour < 9 || context.hour >= 21 };

@id("everyone-reads-orders")
permit (principal, action == Action::"read_order", resource)
when { principal has role };

@id("staff-read-own-branch")
permit (principal in Role::"staff",
        action == Action::"read_customer", resource)
when { principal.branch == resource.branch };

@id("support-reads-assigned")
permit (principal in Role::"support",
        action == Action::"read_customer", resource)
when { resource.assigned.contains(principal) };

@id("managers-read-all")
permit (principal in Role::"manager",
        action in [Action::"read_customer",
                   Action::"list_customers"], resource);
