"""Module to hold the payout items manager."""

from fintoc.mixins import ManagerMixin


class PayoutItemsManager(ManagerMixin):

    """Represents a payout items manager."""

    resource = "payout_item"
    methods = ["list"]

    def _list(self, **kwargs):
        """
        List the items of a payout. ``resource_type`` takes one resource type
        or a list of them, sent as repeated ``resource_type[]`` parameters.
        """
        resource_type = kwargs.pop("resource_type", None)
        if resource_type is not None:
            if isinstance(resource_type, str):
                resource_type = [resource_type]
            kwargs["resource_type[]"] = list(resource_type)
        return super()._list(**kwargs)
