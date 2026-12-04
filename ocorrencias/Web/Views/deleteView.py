from django.http import JsonResponse
from django.views.generic import DeleteView, View
from core.utils import get_licenca_db_config
from ...services.ocorrencia_service import OcorrenciaService
import logging
from django.shortcuts import redirect
from django.contrib import messages

logger = logging.getLogger(__name__)

class OcorrenciaDeleteView(DeleteView):
    def delete(self, request, *args, **kwargs):
            ocorrencia_id = self.kwargs.get('pk')
            slug = self.kwargs.get('slug')
            empresa_id = request.session.get('empresa_id', 1)
            filial_id = request.session.get('filial_id', 1)
            banco = get_licenca_db_config(self.request) or 'default'
            ocorrencia = OcorrenciaService.deletar_ocorrencia(
                banco = banco,
                empresa = empresa_id,
                filial = filial_id,
                id = ocorrencia_id
            )
            if not ocorrencia:
                return JsonResponse({'success': False, 'error': 'Ocorrência não encontrada.'}, status=404)
    
           
            logger.debug(
                "[OcorrenciaDeleteView] Ocorrência deletada ocor_ativ=%s",
                getattr(ocorrencia, 'ocor_ativ', None)
            )
            messages.success(self.request, f"Ocorrência {ocorrencia.ocor_desc} deletada com sucesso.")
    
            return JsonResponse({
                    'status': "success",
                    'ocorrencia_id': ocorrencia.id,
                    'ocor_ativ': ocorrencia.ocor_ativ,
                    'message': f"Ocorrência {ocorrencia.ocor_desc} deletada com sucesso."
                })

class PerfilOcorrenciaToggleView(View):
    def post(self, request, *args, **kwargs):
        perfil_id = self.kwargs.get('pk')
        slug = self.kwargs.get('slug')
        empresa_id = request.session.get('empresa_id', 1)
        filial_id = request.session.get('filial_id', 1)
        banco = get_licenca_db_config(self.request) or 'default'
        perfil = OcorrenciaService.perfil_toggle_ativar(
            banco = banco,
            empresa = empresa_id,
            filial = filial_id,
            id = perfil_id
        )
        if not perfil:
            return JsonResponse({'success': False, 'error': 'Perfil não encontrado.'}, status=404)

       
        logger.debug(
            "[PerfilOcorrenciaToggleView] Status do perfil atualizado pfoc_ativ=%s",
            getattr(perfil, 'pfoc_ativ', None)
        )
        messages.success(self.request, f"Status do perfil {perfil.pfoc_desc} atualizado com sucesso.")

        return JsonResponse({
                'status': "success",
                'perfil_id': perfil.id,
                'pfoc_ativ': perfil.pfoc_ativ,
                'message': f"Status do perfil '{perfil.pfoc_desc}' atualizado com sucesso."
            })