from rest_framework import viewsets, status
from rest_framework.decorators import api_view, action
from rest_framework.response import Response

from .models import Document
from .serializers import DocumentSerializer
from .rag_agent import query_agent
from .tasks import process_pdf


class DocumentViewSet(viewsets.ModelViewSet):
    queryset = Document.objects.all()
    serializer_class = DocumentSerializer

    @action(detail=True, methods=["post"])
    def process(self, request, pk=None):
        """
        Trigger PDF processing (chunking + embedding)
        """
        doc = self.get_object()
        process_pdf.delay(doc.id)

        return Response(
            {"message": "Document processing started"},
            status=status.HTTP_200_OK
        )


@api_view(["POST"])
def query(request):
    """
    Query documents using RAG
    Returns:
    {
      answer: str,
      confidence: int,
      sources: list[str]
    }
    """

    question = request.data.get("question")

    if not question or not question.strip():
        return Response(
            {"error": "Question is required"},
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        result = query_agent(question)

        # Safety check (defensive programming)
        if not isinstance(result, dict):
            return Response(
                {"error": "Invalid response from AI engine"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

        return Response(result, status=status.HTTP_200_OK)

    except Exception as e:
        print("❌ Query error:", str(e))
        return Response(
            {"error": "AI processing failed"},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
