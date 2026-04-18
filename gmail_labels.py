def get_or_create_label(service, label_name):
    labels = service.users().labels().list(userId='me').execute().get('labels', [])

    for label in labels:
        if label['name'].lower() == label_name.lower():
            return label['id']

    label_body = {
        "name": label_name,
        "labelListVisibility": "labelShow",
        "messageListVisibility": "show"
    }

    new_label = service.users().labels().create(userId='me', body=label_body).execute()
    return new_label['id']


def apply_label(service, msg_id, label_id):
    service.users().messages().modify(
        userId='me',
        id=msg_id,
        body={
            "addLabelIds": [label_id]
        }
    ).execute()
