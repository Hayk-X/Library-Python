from django import forms


class ContactForm(forms.Form):
    name = forms.CharField(label="Անուն", max_length=200)
    email = forms.EmailField(label="Էլ. փոստ")
    message = forms.CharField(label="Նամակի բովանդակություն", widget=forms.Textarea)


class ChatMessageForm(forms.Form):
    name = forms.CharField(label="Ձեր անունը", max_length=200, required=False)
    message = forms.CharField(
        label="Գրեք Ձեր հաղորդագրությունը",
        widget=forms.Textarea(attrs={"rows": 3}),
        max_length=1000,
    )
